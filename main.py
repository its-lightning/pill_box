# main.py - Main application entry point
import network
import socket
import time
import ujson
import _thread

import storage
import pills
import email_notify
import network_notify
import hardware
import html_templates

def url_decode(s):
    """Decode URL-encoded string"""
    s = s.replace('+', ' ')
    i = 0
    result = ''
    while i < len(s):
        if s[i] == '%' and i + 2 < len(s):
            try:
                result += chr(int(s[i+1:i+3], 16))
                i += 3
            except:
                result += s[i]
                i += 1
        else:
            result += s[i]
            i += 1
    return result

print("Starting pill_box...")

# Initialize storage first
storage.init_data()

# Setup Access Point
ap = network.WLAN(network.AP_IF)
ap.active(True)
device_name = storage.get_device_name()
ap_name = device_name.replace(' ', '_') + "_Setup"
ap.config(essid=ap_name, password='')  # Open network for easier setup
print("AP active:", ap_name, "at", ap.ifconfig()[0])

# Setup Station mode
sta = network.WLAN(network.STA_IF)
sta.active(True)

saved_ssid, saved_pwd = storage.load_config()
wifi_connected = False
wifi_ip = "Not connected"
wifi_ssid = ""

# Try to connect to saved WiFi
if saved_ssid:
    print("Connecting to saved WiFi:", saved_ssid)
    try:
        sta.disconnect()
        time.sleep(0.5)
        sta.connect(saved_ssid, saved_pwd)
        
        for i in range(15):
            if sta.isconnected():
                wifi_ip = sta.ifconfig()[0]
                wifi_connected = True
                wifi_ssid = saved_ssid
                print("WiFi connected! IP:", wifi_ip)
                break
            time.sleep(1)
        
        if not wifi_connected:
            print("Failed to connect to saved WiFi")
    except Exception as e:
        print("WiFi connection error:", e)

# Initialize hardware
hardware.init_hardware()

last_check_minute = -1

def pill_time_checker():
    """Check for pill times and trigger notifications"""
    global last_check_minute
    while True:
        try:
            import machine
            rtc = machine.RTC()
            dt = rtc.datetime()
            current_minute = dt[4] * 60 + dt[5]
            
            if current_minute != last_check_minute:
                last_check_minute = current_minute
                
                current_pills = pills.get_current_pills()
                if current_pills:
                    print("Pill time alert for", len(current_pills), "pills")
                    hardware.start_alarm()
                    
                    if wifi_connected:
                        email_notify.send_pill_time_notification(current_pills)
                        network_notify.notify_pill_time(current_pills)
            
            hardware.check_button()
            time.sleep(1)
        except Exception as e:
            print("Checker error:", e)
            time.sleep(1)

def notification_loop():
    """Check for missed pills every hour"""
    while True:
        try:
            time.sleep(3600)
            if wifi_connected:
                missed = pills.get_missed_pills()
                if missed:
                    print("Sending notifications for", len(missed), "missed pills")
                    email_notify.send_missed_pill_notification(missed)
        except Exception as e:
            print("Notification error:", e)

# Start background threads
try:
    _thread.start_new_thread(pill_time_checker, ())
    _thread.start_new_thread(notification_loop, ())
    print("Background threads started")
except:
    print("Threading not available")

def parse_request(req):
    """Parse HTTP request"""
    try:
        lines = req.split('\r\n')
        first_line = lines[0].split()
        method = first_line[0] if len(first_line) > 0 else 'GET'
        path = first_line[1] if len(first_line) > 1 else '/'
        
        body = ''
        if method in ['POST', 'DELETE']:
            body_start = False
            for line in lines:
                if body_start:
                    body += line
                elif line == '':
                    body_start = True
        
        return method, path, body
    except Exception as e:
        print("Parse error:", e)
        return 'GET', '/', ''

def send_response(cl, status, content_type, content):
    """Send HTTP response"""
    try:
        response = 'HTTP/1.1 {}\r\n'.format(status)
        response += 'Content-Type: {}\r\n'.format(content_type)
        response += 'Content-Length: {}\r\n'.format(len(content))
        response += 'Connection: close\r\n'
        response += 'Access-Control-Allow-Origin: *\r\n'
        response += '\r\n'
        cl.send(response.encode())
        cl.send(content.encode() if isinstance(content, str) else content)
    except Exception as e:
        print("Send error:", e)

def handle_scan(cl):
    """Handle network scan"""
    try:
        print("Scanning networks...")
        nets = sta.scan()
        result = []
        seen = set()
        
        for n in nets:
            try:
                ssid = n[0].decode('utf-8', 'ignore').strip()
                if ssid and ssid not in seen and len(ssid) > 0:
                    seen.add(ssid)
                    result.append({'ssid': ssid, 'rssi': n[3]})
            except:
                pass
        
        result.sort(key=lambda x: x['rssi'], reverse=True)
        print("Found", len(result), "networks")
        send_response(cl, '200 OK', 'application/json', ujson.dumps(result))
        return True
    except Exception as e:
        print("Scan error:", e)
        send_response(cl, '500 Error', 'application/json', '[]')
        return False

def handle_connect(cl, path):
    """Handle WiFi connection"""
    global wifi_connected, wifi_ip, wifi_ssid, saved_ssid, saved_pwd
    
    try:
        params = {}
        if '?' in path:
            query = path.split('?')[1]
            for part in query.split('&'):
                if '=' in part:
                    key, val = part.split('=', 1)
                    params[key] = url_decode(val)
        
        ssid = params.get('ssid', '').strip()
        pwd = params.get('pwd', '').strip()
        name = params.get('name', '').strip()
        
        print("Connect request - SSID:", ssid, "Name:", name)
        
        if not ssid:
            send_response(cl, '400 Bad Request', 'application/json', 
                         '{"success":false,"error":"Missing SSID"}')
            return False
        
        # Save device name if provided
        if name:
            storage.set_device_name(name)
            new_ap_name = name.replace(' ', '_') + "_Setup"
            ap.config(essid=new_ap_name)
            print("Device renamed to:", name)
        
        # Disconnect and connect to new WiFi
        print("Connecting to:", ssid)
        sta.disconnect()
        time.sleep(1)
        sta.connect(ssid, pwd)
        
        connected = False
        new_ip = ""
        
        for i in range(20):
            if sta.isconnected():
                connected = True
                new_ip = sta.ifconfig()[0]
                print("Connected! IP:", new_ip)
                break
            print("Waiting for connection... attempt", i+1)
            time.sleep(1)
        
        if connected:
            # Save configuration
            storage.save_config(ssid, pwd)
            wifi_connected = True
            wifi_ip = new_ip
            wifi_ssid = ssid
            saved_ssid = ssid
            saved_pwd = pwd
            
            response = ujson.dumps({'success': True, 'ip': new_ip, 'ssid': ssid})
            send_response(cl, '200 OK', 'application/json', response)
            print("Connection successful!")
            return True
        else:
            print("Connection failed")
            send_response(cl, '200 OK', 'application/json', 
                         '{"success":false,"error":"Connection timeout"}')
            return False
            
    except Exception as e:
        print("Connect error:", e)
        send_response(cl, '500 Error', 'application/json', 
                     '{"success":false,"error":"Server error"}')
        return False

# Start web server
s = socket.socket()
s.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
s.bind(('0.0.0.0', 80))
s.listen(5)

print("\n" + "="*50)
print("Server ready!")
print("="*50)
print("Setup page (AP): http://192.168.4.1")
if wifi_connected:
    print("Main app (WiFi): http://{}".format(wifi_ip))
print("="*50 + "\n")

# Main server loop
while True:
    try:
        cl, addr = s.accept()
        cl.settimeout(10.0)
        
        try:
            req = cl.recv(4096).decode('utf-8', 'ignore')
        except:
            cl.close()
            continue
        
        if not req or len(req) < 10:
            cl.close()
            continue
        
        method, path, body = parse_request(req)
        
        # Determine if request is from AP or WiFi
        is_ap = addr[0].startswith('192.168.4')
        
        print("{} {} from {} {}".format(method, path, addr[0], 
                                         "(AP)" if is_ap else "(WiFi)"))
        
        # Route handlers
        if path == '/' or path.startswith('/?'):
            if is_ap:
                # Show setup page on AP
                if wifi_connected:
                    html = html_templates.get_ap_status_page(device_name, wifi_ip, wifi_ssid)
                else:
                    html = html_templates.get_network_setup_page()
                send_response(cl, '200 OK', 'text/html', html)
            else:
                # Show main app on WiFi
                html = html_templates.get_main_page_html()
                send_response(cl, '200 OK', 'text/html', html)
        
        elif path == '/scan':
            handle_scan(cl)
        
        elif path.startswith('/connect'):
            handle_connect(cl, path)
        
        elif path == '/setup':
            html = html_templates.get_wifi_setup_html()
            send_response(cl, '200 OK', 'text/html', html)
        
        elif path == '/reset-device':
            html = '<html><body><h1>Resetting device...</h1><p>Please wait</p></body></html>'
            send_response(cl, '200 OK', 'text/html', html)
            cl.close()
            time.sleep(2)
            storage.delete_config()
            storage.set_device_name('Pill Box')
            import machine
            machine.reset()
        
        elif path == '/api/device/buzzer' and method == 'POST':
            enabled = body == '1'
            storage.set_buzzer_enabled(enabled)
            if not enabled:
                hardware.stop_alarm()
            send_response(cl, '200 OK', 'text/plain', 'OK')
        
        elif path == '/api/pills' and method == 'GET':
            all_pills = pills.get_all_pills()
            send_response(cl, '200 OK', 'application/json', ujson.dumps(all_pills))
        
        elif path == '/api/pills' and method == 'POST':
            data = ujson.loads(body)
            pills.add_pill(data['name'], data['dosage'], data['time'], data['days'])
            send_response(cl, '200 OK', 'text/plain', 'OK')
        
        elif path.startswith('/api/pills/') and method == 'DELETE':
            pill_id = int(path.split('/')[-1])
            pills.delete_pill(pill_id)
            send_response(cl, '200 OK', 'text/plain', 'OK')
        
        elif path.startswith('/api/take/') and method == 'POST':
            pill_id = int(path.split('/')[-1])
            pills.mark_pill_taken(pill_id)
            hardware.stop_alarm()
            send_response(cl, '200 OK', 'text/plain', 'OK')
        
        elif path == '/api/emails' and method == 'GET':
            all_emails = email_notify.get_all_emails()
            send_response(cl, '200 OK', 'application/json', ujson.dumps(all_emails))
        
        elif path == '/api/emails' and method == 'POST':
            email_notify.add_email(body)
            send_response(cl, '200 OK', 'text/plain', 'OK')
        
        elif path.startswith('/api/emails/') and method == 'DELETE':
            index = int(path.split('/')[-1])
            email_notify.delete_email(index)
            send_response(cl, '200 OK', 'text/plain', 'OK')
        
        else:
            send_response(cl, '404 Not Found', 'text/html', 
                         '<html><body><h1>404 - Not Found</h1></body></html>')
        
        cl.close()
    
    except Exception as e:
        print("Request error:", e)
        try:
            cl.close()
        except:
            pass
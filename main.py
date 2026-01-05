# main.py - Main entry point with debugging
import network
import socket
import time
import ujson
import machine

from config import AP_IP
from data_manager import data_manager
from hardware import hardware
from pill_tracker import pill_tracker
from notifier import notifier
from web_ui import setup_page, status_page, main_page
from time_utils import get_time_str

print("Starting Pill Box...")

# Setup Access Point
ap = network.WLAN(network.AP_IF)
ap.active(True)
ap_name = data_manager.get_device_name().replace(' ', '_') + '_Setup'
ap.config(essid=ap_name, password='')
print("AP:", ap_name, "at", AP_IP)

# Setup Station
sta = network.WLAN(network.STA_IF)
sta.active(True)

# Try saved WiFi
wifi_connected = False
wifi_ip = None
wifi_ssid = None

saved_ssid, saved_pwd = data_manager.load_wifi()
if saved_ssid:
    print("Connecting to:", saved_ssid)
    sta.connect(saved_ssid, saved_pwd)
    for _ in range(15):
        if sta.isconnected():
            wifi_ip = sta.ifconfig()[0]
            wifi_connected = True
            wifi_ssid = saved_ssid
            print("Connected! IP:", wifi_ip)
            break
        time.sleep(1)

# Background tasks
last_check = -1
last_daily = None
last_weekly = None
last_monthly = None

def monitor_pills():
    """Monitor pill times and send notifications"""
    global last_check, last_daily, last_weekly, last_monthly, wifi_connected
    
    while True:
        try:
            rtc = machine.RTC()
            dt = rtc.datetime()
            minute = dt[4] * 60 + dt[5]
            date = "{}-{:02d}-{:02d}".format(dt[0], dt[1], dt[2])
            day = dt[3]
            
            # Check pill times
            if minute != last_check:
                last_check = minute
                current = pill_tracker.get_current_pills()
                if current:
                    print("Pill alert:", len(current), "pills")
                    hardware.start_alarm()
                    if wifi_connected:
                        notifier.notify_pill_time(current)
            
            # Daily report (at 20:00)
            if dt[4] == 20 and dt[5] == 0 and date != last_daily:
                last_daily = date
                missed = pill_tracker.get_missed_pills()
                notifier.send_daily_report(missed)
                print("Daily report sent")
            
            # Weekly report (Sunday at 20:00)
            if day == 7 and dt[4] == 20 and dt[5] == 0 and date != last_weekly:
                last_weekly = date
                week = pill_tracker.get_week_overview()
                notifier.send_weekly_report(week)
                print("Weekly report sent")
            
            # Monthly report (1st of month at 20:00)
            if dt[2] == 1 and dt[4] == 20 and dt[5] == 0 and date != last_monthly:
                last_monthly = date
                notifier.send_monthly_report()
                print("Monthly report sent")
            
            hardware.check_button()
            time.sleep(1)
        except Exception as e:
            print("Monitor error:", e)
            time.sleep(1)

# Try to start background thread
try:
    import _thread
    _thread.start_new_thread(monitor_pills, ())
    print("Background monitoring started")
except:
    print("Threading unavailable - monitoring disabled")

# HTTP helpers
def parse_req(req):
    lines = req.split('\r\n')
    parts = lines[0].split()
    method = parts[0] if parts else 'GET'
    path = parts[1] if len(parts) > 1 else '/'
    body = ''
    if '\r\n\r\n' in req:
        body = req.split('\r\n\r\n')[1]
    return method, path, body

def send(cl, status, ctype, content):
    try:
        resp = 'HTTP/1.1 {}\r\nContent-Type: {}\r\nConnection: close\r\nAccess-Control-Allow-Origin: *\r\n\r\n'.format(status, ctype)
        cl.send(resp.encode())
        cl.send(content.encode() if isinstance(content, str) else content)
    except Exception as e:
        print("Send error:", e)

def url_decode(s):
    s = s.replace('+', ' ')
    result = ''
    i = 0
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

# Start server
s = socket.socket()
s.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
s.bind(('0.0.0.0', 80))
s.listen(5)

print("\n" + "="*40)
print("Server ready!")
print("Setup: http://{}".format(AP_IP))
if wifi_connected:
    print("App: http://{}".format(wifi_ip))
print("="*40 + "\n")

# Main loop
while True:
    cl = None
    try:
        cl, addr = s.accept()
        cl.settimeout(5.0)
        
        try:
            req = cl.recv(2048).decode('utf-8', 'ignore')
        except:
            if cl:
                cl.close()
            continue
        
        if len(req) < 10:
            if cl:
                cl.close()
            continue
        
        method, path, body = parse_req(req)
        is_ap = addr[0].startswith('192.168.4')
        
        print("{} {} from {}".format(method, path, "AP" if is_ap else "WiFi"))
        
        # Routes
        if path == '/':
            if is_ap:
                html = status_page(data_manager.get_device_name(), wifi_ip, wifi_ssid) if wifi_connected else setup_page()
            else:
                html = main_page()
            send(cl, '200 OK', 'text/html', html)
        
        elif path == '/scan':
            print("SCAN: Starting WiFi scan...")
            try:
                nets = sta.scan()
                print("SCAN: Found", len(nets), "networks")
                
                result = []
                seen = set()
                
                for n in nets:
                    try:
                        ssid = n[0].decode('utf-8', 'ignore').strip()
                        rssi = n[3]
                        
                        if ssid and ssid not in seen and len(ssid) > 0:
                            seen.add(ssid)
                            result.append({'ssid': ssid, 'rssi': rssi})
                    except Exception as e:
                        print("SCAN: Error processing network:", e)
                
                result.sort(key=lambda x: x['rssi'], reverse=True)
                print("SCAN: Sending", len(result), "unique networks")
                send(cl, '200 OK', 'application/json', ujson.dumps(result))
            except Exception as e:
                print("SCAN: Error during scan:", e)
                send(cl, '500 Error', 'application/json', '[]')
        
        elif path.startswith('/connect'):
            print("CONNECT: Processing connection request")
            params = {}
            if '?' in path:
                for p in path.split('?')[1].split('&'):
                    if '=' in p:
                        k, v = p.split('=', 1)
                        params[k] = url_decode(v)
            
            ssid = params.get('ssid', '').strip()
            pwd = params.get('pwd', '')
            name = params.get('name', '').strip()
            
            print("CONNECT: SSID:", ssid, "Name:", name)
            
            if name:
                data_manager.set_device_name(name)
                ap.config(essid=name.replace(' ', '_') + '_Setup')
                print("CONNECT: Device renamed to", name)
            
            if ssid:
                print("CONNECT: Attempting to connect to", ssid)
                sta.disconnect()
                time.sleep(0.5)
                sta.connect(ssid, pwd)
                
                connected = False
                for i in range(20):
                    if sta.isconnected():
                        connected = True
                        wifi_ip = sta.ifconfig()[0]
                        wifi_ssid = ssid
                        wifi_connected = True
                        data_manager.save_wifi(ssid, pwd)
                        print("CONNECT: Success! IP:", wifi_ip)
                        break
                    print("CONNECT: Waiting... attempt", i+1)
                    time.sleep(1)
                
                if connected:
                    send(cl, '200 OK', 'application/json', 
                         ujson.dumps({'success': True, 'ip': wifi_ip, 'ssid': ssid}))
                else:
                    print("CONNECT: Failed to connect")
                    send(cl, '200 OK', 'application/json', 
                         ujson.dumps({'success': False}))
            else:
                print("CONNECT: No SSID provided")
                send(cl, '400 Bad Request', 'application/json', 
                     ujson.dumps({'success': False, 'error': 'No SSID'}))
        
        elif path == '/reset':
            send(cl, '200 OK', 'text/html', '<h1>Resetting...</h1>')
            if cl:
                cl.close()
            time.sleep(1)
            data_manager.delete_wifi()
            machine.reset()
        
        elif path == '/api/pills' and method == 'GET':
            send(cl, '200 OK', 'application/json', ujson.dumps(data_manager.get_pills()))
        
        elif path == '/api/pills' and method == 'POST':
            data = ujson.loads(body)
            data_manager.add_pill(data['name'], data['dosage'], data['time'], data['days'])
            send(cl, '200 OK', 'text/plain', 'OK')
        
        elif path.startswith('/api/pills/') and method == 'DELETE':
            pill_id = int(path.split('/')[-1])
            data_manager.delete_pill(pill_id)
            send(cl, '200 OK', 'text/plain', 'OK')
            print("Deleted pill:", pill_id)
        
        elif path.startswith('/api/take/'):
            pill_id = int(path.split('/')[-1])
            pill_tracker.mark_taken(pill_id)
            hardware.stop_alarm()
            send(cl, '200 OK', 'text/plain', 'OK')
            print("Marked pill as taken:", pill_id)
        
        elif path == '/api/emails' and method == 'GET':
            send(cl, '200 OK', 'application/json', ujson.dumps(data_manager.get_emails()))
        
        elif path == '/api/emails' and method == 'POST':
            data_manager.add_email(body.strip())
            send(cl, '200 OK', 'text/plain', 'OK')
        
        elif path.startswith('/api/emails/') and method == 'DELETE':
            idx = int(path.split('/')[-1])
            data_manager.delete_email(idx)
            send(cl, '200 OK', 'text/plain', 'OK')
        
        elif path.startswith('/api/test-email/'):
            idx = int(path.split('/')[-1])
            emails = data_manager.get_emails()
            if 0 <= idx < len(emails):
                email = emails[idx]
                print("Sending test email to:", email)
                success = notifier.send_email(
                    email,
                    data_manager.get_device_name() + " - Test Email",
                    "This is a test email from your Pill Box device.\n\nIf you received this, email notifications are working correctly!"
                )
                send(cl, '200 OK', 'application/json', ujson.dumps({'success': success}))
                print("Test email result:", success)
            else:
                send(cl, '400 Bad Request', 'text/plain', 'Invalid email index')
        
        elif path == '/api/buzzer' and method == 'POST':
            data_manager.set_buzzer(body == '1')
            if body != '1':
                hardware.stop_alarm()
            send(cl, '200 OK', 'text/plain', 'OK')
        
        elif path.startswith('/api/notif/') and method == 'POST':
            notif_type = path.split('/')[-1]
            data_manager.set_notification(notif_type, body == '1')
            send(cl, '200 OK', 'text/plain', 'OK')
        
        else:
            print("404: Path not found:", path)
            send(cl, '404 Not Found', 'text/html', '<h1>404</h1>')
        
        if cl:
            cl.close()
    
    except Exception as e:
        print("Request error:", e)
        import sys
        sys.print_exception(e)
        try:
            if cl:
                cl.close()
        except:
            pass
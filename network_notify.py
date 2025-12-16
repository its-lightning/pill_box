# network_notify.py - Network broadcast notifications
import socket
import storage

BROADCAST_PORT = 9999

def send_network_notification(message):
    """Send UDP broadcast notification to all devices on network"""
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        s.setsockopt(socket.SOL_SOCKET, socket.SO_BROADCAST, 1)
        s.sendto(message.encode(), ('<broadcast>', BROADCAST_PORT))
        s.close()
        print("Broadcast sent:", message)
        return True
    except Exception as e:
        print("Broadcast error:", e)
        return False

def notify_pill_time(pills):
    """Notify network that it's time to take pills"""
    if not pills:
        return
    
    device_name = storage.get_device_name()
    pill_names = ", ".join([p['name'] for p in pills])
    
    message = "PILL_ALERT|{}|{}".format(device_name, pill_names)
    send_network_notification(message)
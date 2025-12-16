# storage.py - Handles all file operations
import ujson

CONFIG_FILE = 'wifi_config.txt'
PILLS_FILE = 'pills.json'
EMAIL_FILE = 'emails.json'
TRACKING_FILE = 'tracking.json'
DEVICE_FILE = 'device_config.json'

def load_config():
    """Load WiFi configuration"""
    try:
        with open(CONFIG_FILE, 'r') as f:
            lines = f.read().split('\n')
            if len(lines) >= 2:
                return lines[0], lines[1]
    except:
        pass
    return None, None

def save_config(ssid, password):
    """Save WiFi configuration"""
    with open(CONFIG_FILE, 'w') as f:
        f.write(ssid + '\n' + password)

def load_json(filename):
    """Load JSON file"""
    try:
        with open(filename, 'r') as f:
            return ujson.loads(f.read())
    except:
        return None

def save_json(filename, data):
    """Save JSON file"""
    with open(filename, 'w') as f:
        f.write(ujson.dumps(data))

def init_data():
    """Initialize all data files"""
    if load_json(PILLS_FILE) is None:
        save_json(PILLS_FILE, [])
    if load_json(EMAIL_FILE) is None:
        save_json(EMAIL_FILE, [])
    if load_json(TRACKING_FILE) is None:
        save_json(TRACKING_FILE, {})
    if load_json(DEVICE_FILE) is None:
        save_json(DEVICE_FILE, {'name': 'Pill Box', 'buzzer_enabled': True})

def delete_config():
    """Delete WiFi configuration"""
    try:
        import os
        os.remove(CONFIG_FILE)
    except:
        pass

def get_device_name():
    """Get device name"""
    config = load_json(DEVICE_FILE) or {}
    return config.get('name', 'Pill Box')

def set_device_name(name):
    """Set device name"""
    config = load_json(DEVICE_FILE) or {}
    config['name'] = name
    save_json(DEVICE_FILE, config)

def is_buzzer_enabled():
    """Check if buzzer is enabled"""
    config = load_json(DEVICE_FILE) or {}
    return config.get('buzzer_enabled', True)

def set_buzzer_enabled(enabled):
    """Enable or disable buzzer"""
    config = load_json(DEVICE_FILE) or {}
    config['buzzer_enabled'] = enabled
    save_json(DEVICE_FILE, config)
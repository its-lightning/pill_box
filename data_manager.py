# data_manager.py - Centralized data management
import ujson
from config import CONFIG_FILE, DATA_FILE

class DataManager:
    def __init__(self):
        self.data = self._load_data()
    
    def _load_data(self):
        """Load all data from file"""
        try:
            with open(DATA_FILE, 'r') as f:
                return ujson.loads(f.read())
        except:
            return {
                'device_name': 'Pill Box',
                'buzzer_enabled': True,
                'pills': [],
                'emails': [],
                'notifications': {
                    'instant': True,
                    'daily': False,
                    'weekly': False,
                    'monthly': False
                },
                'tracking': {}
            }
    
    def save(self):
        """Save all data to file"""
        with open(DATA_FILE, 'w') as f:
            f.write(ujson.dumps(self.data))
    
    # WiFi config
    def load_wifi(self):
        try:
            with open(CONFIG_FILE, 'r') as f:
                lines = f.read().split('\n')
                return lines[0], lines[1] if len(lines) >= 2 else ''
        except:
            return None, None
    
    def save_wifi(self, ssid, password):
        with open(CONFIG_FILE, 'w') as f:
            f.write(ssid + '\n' + password)
    
    def delete_wifi(self):
        try:
            import os
            os.remove(CONFIG_FILE)
        except:
            pass
    
    # Device settings
    def get_device_name(self):
        return self.data.get('device_name', 'Pill Box')
    
    def set_device_name(self, name):
        self.data['device_name'] = name
        self.save()
    
    def is_buzzer_enabled(self):
        return self.data.get('buzzer_enabled', True)
    
    def set_buzzer(self, enabled):
        self.data['buzzer_enabled'] = enabled
        self.save()
    
    # Pills
    def get_pills(self):
        return self.data.get('pills', [])
    
    def add_pill(self, name, dosage, time, days):
        pills = self.get_pills()
        new_id = max([p['id'] for p in pills] + [0]) + 1
        pills.append({'id': new_id, 'name': name, 'dosage': dosage, 'time': time, 'days': days})
        self.data['pills'] = pills
        self.save()
        return new_id
    
    def delete_pill(self, pill_id):
        self.data['pills'] = [p for p in self.get_pills() if p['id'] != pill_id]
        # Clean tracking data
        for week in self.data.get('tracking', {}).values():
            for day in week.values():
                day.pop(str(pill_id), None)
        self.save()
    
    # Tracking
    def mark_taken(self, pill_id, week_key, day):
        tracking = self.data.get('tracking', {})
        if week_key not in tracking:
            tracking[week_key] = {}
        if str(day) not in tracking[week_key]:
            tracking[week_key][str(day)] = {}
        tracking[week_key][str(day)][str(pill_id)] = True
        self.data['tracking'] = tracking
        self.save()
    
    def is_taken(self, pill_id, week_key, day):
        return self.data.get('tracking', {}).get(week_key, {}).get(str(day), {}).get(str(pill_id), False)
    
    def cleanup_old_weeks(self, current_week):
        tracking = self.data.get('tracking', {})
        self.data['tracking'] = {k: v for k, v in tracking.items() if k == current_week}
        self.save()
    
    # Emails
    def get_emails(self):
        return self.data.get('emails', [])
    
    def add_email(self, email):
        emails = self.get_emails()
        if email not in emails:
            emails.append(email)
            self.data['emails'] = emails
            self.save()
    
    def delete_email(self, index):
        emails = self.get_emails()
        if 0 <= index < len(emails):
            emails.pop(index)
            self.data['emails'] = emails
            self.save()
    
    # Notification settings
    def get_notifications(self):
        return self.data.get('notifications', {
            'instant': True, 'daily': False, 'weekly': False, 'monthly': False
        })
    
    def set_notification(self, notif_type, enabled):
        notifs = self.get_notifications()
        notifs[notif_type] = enabled
        self.data['notifications'] = notifs
        self.save()

# Create global instance - THIS is what gets imported
data_manager = DataManager()
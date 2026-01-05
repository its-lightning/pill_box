# notifier.py - Email notification handler
import socket
import ubinascii
from config import SMTP_SERVER, SMTP_PORT, SENDER_EMAIL, SENDER_PASSWORD
from data_manager import data_manager

class Notifier:
    def __init__(self):
        self.data_manager = data_manager
    
    def send_email(self, to_email, subject, body):
        """Send email via SMTP"""
        try:
            s = socket.socket()
            addr = socket.getaddrinfo(SMTP_SERVER, SMTP_PORT)[0][-1]
            s.connect(addr)
            s.recv(512)
            
            s.send(b'EHLO micropython\r\n')
            s.recv(512)
            s.send(b'STARTTLS\r\n')
            s.recv(512)
            s.send(b'AUTH LOGIN\r\n')
            s.recv(512)
            s.send(ubinascii.b2a_base64(SENDER_EMAIL.encode()) + b'\r\n')
            s.recv(512)
            s.send(ubinascii.b2a_base64(SENDER_PASSWORD.encode()) + b'\r\n')
            s.recv(512)
            s.send('MAIL FROM:<{}>\r\n'.format(SENDER_EMAIL).encode())
            s.recv(512)
            s.send('RCPT TO:<{}>\r\n'.format(to_email).encode())
            s.recv(512)
            s.send(b'DATA\r\n')
            s.recv(512)
            
            msg = 'From: {}\r\nTo: {}\r\nSubject: {}\r\n\r\n{}\r\n.\r\n'.format(
                SENDER_EMAIL, to_email, subject, body)
            s.send(msg.encode())
            s.recv(512)
            s.send(b'QUIT\r\n')
            s.close()
            return True
        except Exception as e:
            print("Email error:", e)
            return False
    
    def notify_pill_time(self, pills):
        """Send instant notification for pill time"""
        if not pills or not self.data_manager.get_notifications()['instant']:
            return
        
        device = self.data_manager.get_device_name()
        subject = "{} - Time to Take Medication".format(device)
        body = "It's time to take:\n\n"
        for p in pills:
            body += "- {} ({})\n".format(p['name'], p['dosage'])
        
        for email in self.data_manager.get_emails():
            self.send_email(email, subject, body)
    
    def send_daily_report(self, missed_pills):
        """Send daily report"""
        if not self.data_manager.get_notifications()['daily']:
            return
        
        device = self.data_manager.get_device_name()
        subject = "{} - Daily Report".format(device)
        
        if missed_pills:
            body = "Missed medications today:\n\n"
            for p in missed_pills:
                body += "- {} ({}) at {}\n".format(p['name'], p['dosage'], p['time'])
        else:
            body = "All medications taken on time today!"
        
        for email in self.data_manager.get_emails():
            self.send_email(email, subject, body)
    
    def send_weekly_report(self, week_stats):
        """Send weekly report"""
        if not self.data_manager.get_notifications()['weekly']:
            return
        
        device = self.data_manager.get_device_name()
        subject = "{} - Weekly Report".format(device)
        days = ['Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat', 'Sun']
        
        body = "Weekly medication summary:\n\n"
        for stat in week_stats:
            body += "{}: {}/{} taken\n".format(days[stat['day']], stat['taken'], stat['total'])
        
        for email in self.data_manager.get_emails():
            self.send_email(email, subject, body)
    
    def send_monthly_report(self):
        """Send monthly report - simplified version"""
        if not self.data_manager.get_notifications()['monthly']:
            return
        
        device = self.data_manager.get_device_name()
        subject = "{} - Monthly Report".format(device)
        body = "Monthly medication tracking report.\n\nCheck your device for detailed statistics."
        
        for email in self.data_manager.get_emails():
            self.send_email(email, subject, body)

# Create global instance
notifier = Notifier()
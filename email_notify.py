# email_notify.py - Handles email operations
import storage
import socket

SMTP_SERVER = 'smtp.gmail.com'
SMTP_PORT = 587
SENDER_EMAIL = 'pillbox.notifications@gmail.com'
SENDER_PASSWORD = 'czfevruzlvtvwsgm'

def add_email(email):
    """Add an email address"""
    emails = storage.load_json(storage.EMAIL_FILE) or []
    emails.append(email)
    storage.save_json(storage.EMAIL_FILE, emails)
    return True

def delete_email(index):
    """Delete an email address"""
    emails = storage.load_json(storage.EMAIL_FILE) or []
    if 0 <= index < len(emails):
        emails.pop(index)
        storage.save_json(storage.EMAIL_FILE, emails)
        return True
    return False

def get_all_emails():
    """Get all email addresses"""
    return storage.load_json(storage.EMAIL_FILE) or []

def send_email_simple(to_email, subject, body):
    """Send email using simple SMTP"""
    try:
        s = socket.socket()
        addr = socket.getaddrinfo(SMTP_SERVER, SMTP_PORT)[0][-1]
        s.connect(addr)
        s.recv(512)
        
        s.send(b'EHLO micropython\r\n')
        s.recv(512)
        
        s.send(b'STARTTLS\r\n')
        s.recv(512)
        
        import ubinascii
        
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
        
        msg = 'From: {}\r\n'.format(SENDER_EMAIL)
        msg += 'To: {}\r\n'.format(to_email)
        msg += 'Subject: {}\r\n\r\n'.format(subject)
        msg += body + '\r\n.\r\n'
        
        s.send(msg.encode())
        s.recv(512)
        
        s.send(b'QUIT\r\n')
        s.close()
        
        return True
    except Exception as e:
        print("Email error:", e)
        return False

def send_pill_time_notification(pills):
    """Send notification that it's time to take pills"""
    if not pills:
        return
    
    emails = get_all_emails()
    if not emails:
        return
    
    device_name = storage.get_device_name()
    
    subject = "{} - Time to Take Medication".format(device_name)
    body = "It's time to take medication from {}:\n\n".format(device_name)
    
    for pill in pills:
        body += "- {} ({})\n".format(pill['name'], pill['dosage'])
    
    body += "\nPlease take your medication now."
    
    for email in emails:
        send_email_simple(email, subject, body)
        print("Sent notification to:", email)

def send_missed_pill_notification(missed_pills):
    """Send notification for missed pills"""
    if not missed_pills:
        return
    
    emails = get_all_emails()
    if not emails:
        return
    
    device_name = storage.get_device_name()
    
    subject = "{} - Missed Medication".format(device_name)
    body = "The following medications from {} have not been taken:\n\n".format(device_name)
    
    for pill in missed_pills:
        body += "- {} ({}) scheduled for {}\n".format(
            pill['name'], pill['dosage'], pill['time']
        )
    
    body += "\nPlease take your medication as soon as possible."
    
    for email in emails:
        send_email_simple(email, subject, body)
        print("Sent notification to:", email)
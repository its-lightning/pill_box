# hardware.py - Buzzer and button control
from machine import Pin, PWM
from config import BUZZER_PIN, BUTTON_PIN

class Hardware:
    def __init__(self):
        self.buzzer = None
        self.button = None
        self.alarm_active = False
        self.data_manager = None  # Will be set after import
        self.init()
    
    def init(self):
        try:
            self.buzzer = PWM(Pin(BUZZER_PIN), freq=2000, duty=0)
            self.button = Pin(BUTTON_PIN, Pin.IN, Pin.PULL_UP)
            print("Hardware initialized")
        except Exception as e:
            print("Hardware init error:", e)
    
    def start_alarm(self):
        # Import here to avoid circular dependency
        if self.data_manager is None:
            from data_manager import data_manager
            self.data_manager = data_manager
        
        if self.buzzer and self.data_manager.is_buzzer_enabled():
            self.alarm_active = True
            self.buzzer.duty(512)
    
    def stop_alarm(self):
        if self.buzzer:
            self.alarm_active = False
            self.buzzer.duty(0)
    
    def check_button(self):
        """Check if button pressed and stop alarm"""
        if self.alarm_active and self.button and self.button.value() == 0:
            self.stop_alarm()
            return True
        return False

# Create global instance
hardware = Hardware()
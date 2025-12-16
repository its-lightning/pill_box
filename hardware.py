# hardware.py - Hardware control (buzzer and button)
from machine import Pin, PWM
import time
import storage

BUZZER_PIN = 25
BUTTON_PIN = 26

buzzer = None
button = None
alarm_active = False

def init_hardware():
    """Initialize hardware pins"""
    global buzzer, button
    try:
        buzzer = PWM(Pin(BUZZER_PIN), freq=2000, duty=0)
        button = Pin(BUTTON_PIN, Pin.IN, Pin.PULL_UP)
        print("Hardware initialized")
    except Exception as e:
        print("Hardware init error:", e)

def start_alarm():
    """Start the buzzer alarm"""
    global alarm_active
    if buzzer and storage.is_buzzer_enabled():
        alarm_active = True
        buzzer.duty(512)
        print("Alarm started")

def stop_alarm():
    """Stop the buzzer alarm"""
    global alarm_active
    if buzzer:
        alarm_active = False
        buzzer.duty(0)
        print("Alarm stopped")

def is_alarm_active():
    """Check if alarm is currently active"""
    return alarm_active

def is_button_pressed():
    """Check if button is pressed"""
    if button:
        return button.value() == 0
    return False

def check_button():
    """Check button and stop alarm if pressed"""
    if is_alarm_active() and is_button_pressed():
        stop_alarm()
        time.sleep(0.2)
        return True
    return False
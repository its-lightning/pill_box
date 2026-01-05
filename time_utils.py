# time_utils.py - Time handling utilities
import machine

def get_datetime():
    """Get current datetime tuple"""
    rtc = machine.RTC()
    return rtc.datetime()

def get_day_of_week():
    """Get day of week (0=Mon, 6=Sun)"""
    dt = get_datetime()
    return (dt[3] - 1) % 7

def get_time_str():
    """Get current time as HH:MM"""
    dt = get_datetime()
    return "{:02d}:{:02d}".format(dt[4], dt[5])

def get_week_key():
    """Get week identifier (Monday's date YYYY-MM-DD)"""
    dt = get_datetime()
    day_of_week = get_day_of_week()
    day = dt[2] - day_of_week
    return "{}-{:02d}-{:02d}".format(dt[0], dt[1], day)

def get_date_str():
    """Get current date as YYYY-MM-DD"""
    dt = get_datetime()
    return "{}-{:02d}-{:02d}".format(dt[0], dt[1], dt[2])
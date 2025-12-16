# pills.py - Handles pill operations
import storage

def get_day_of_week():
    """Get current day of week (0=Monday, 6=Sunday)"""
    import machine
    rtc = machine.RTC()
    dt = rtc.datetime()
    return (dt[3] - 1) % 7

def get_current_time():
    """Get current time as HH:MM string"""
    import machine
    rtc = machine.RTC()
    dt = rtc.datetime()
    return "{:02d}:{:02d}".format(dt[4], dt[5])

def get_week_key():
    """Get week identifier (Monday's date)"""
    import machine
    rtc = machine.RTC()
    dt = rtc.datetime()
    year, month, day = dt[0], dt[1], dt[2]
    day_of_week = (dt[3] - 1) % 7
    week_monday_day = day - day_of_week
    return "{}-{:02d}-{:02d}".format(year, month, week_monday_day)

def check_and_reset_week():
    """Reset tracking data for old weeks"""
    tracking = storage.load_json(storage.TRACKING_FILE) or {}
    current_week = get_week_key()
    
    keys_to_delete = [k for k in tracking.keys() if k != current_week]
    for key in keys_to_delete:
        del tracking[key]
    
    if current_week not in tracking:
        tracking[current_week] = {}
    
    storage.save_json(storage.TRACKING_FILE, tracking)
    return tracking

def get_pills_for_day(day):
    """Get all pills scheduled for a specific day"""
    pills = storage.load_json(storage.PILLS_FILE) or []
    return [p for p in pills if day in p['days']]

def get_pill_status_for_day(day):
    """Get pills with taken status for a specific day"""
    tracking = check_and_reset_week()
    week = get_week_key()
    day_pills = get_pills_for_day(day)
    day_tracking = tracking[week].get(str(day), {})
    
    pills_with_status = []
    for pill in day_pills:
        pill_copy = pill.copy()
        pill_copy['taken'] = day_tracking.get(str(pill['id']), False)
        pills_with_status.append(pill_copy)
    
    return pills_with_status

def get_week_overview():
    """Get pill counts for entire week"""
    tracking = check_and_reset_week()
    pills = storage.load_json(storage.PILLS_FILE) or []
    week = get_week_key()
    
    week_stats = []
    for d in range(7):
        day_pills = [p for p in pills if d in p['days']]
        day_tracking = tracking[week].get(str(d), {})
        taken_count = sum(1 for p in day_pills if day_tracking.get(str(p['id']), False))
        week_stats.append({'day': d, 'taken': taken_count, 'total': len(day_pills)})
    
    return week_stats

def mark_pill_taken(pill_id, day=None):
    """Mark a pill as taken"""
    if day is None:
        day = get_day_of_week()
    
    tracking = check_and_reset_week()
    week = get_week_key()
    day_str = str(day)
    
    if day_str not in tracking[week]:
        tracking[week][day_str] = {}
    
    tracking[week][day_str][str(pill_id)] = True
    storage.save_json(storage.TRACKING_FILE, tracking)
    return True

def add_pill(name, dosage, time, days):
    """Add a new pill"""
    pills = storage.load_json(storage.PILLS_FILE) or []
    new_id = max([p['id'] for p in pills] + [0]) + 1
    
    new_pill = {'id': new_id, 'name': name, 'dosage': dosage, 'time': time, 'days': days}
    pills.append(new_pill)
    storage.save_json(storage.PILLS_FILE, pills)
    return new_pill

def delete_pill(pill_id):
    """Delete a pill and its tracking data"""
    pills = storage.load_json(storage.PILLS_FILE) or []
    pills = [p for p in pills if p['id'] != pill_id]
    storage.save_json(storage.PILLS_FILE, pills)
    
    tracking = storage.load_json(storage.TRACKING_FILE) or {}
    pill_id_str = str(pill_id)
    
    for week_key in tracking.keys():
        for day_key in tracking[week_key].keys():
            if pill_id_str in tracking[week_key][day_key]:
                del tracking[week_key][day_key][pill_id_str]
    
    storage.save_json(storage.TRACKING_FILE, tracking)
    return True

def get_all_pills():
    """Get all pills"""
    return storage.load_json(storage.PILLS_FILE) or []

def get_missed_pills():
    """Get list of pills that are overdue today"""
    day = get_day_of_week()
    pills = get_pill_status_for_day(day)
    current_time = get_current_time()
    
    missed = []
    for pill in pills:
        if not pill['taken'] and pill['time'] < current_time:
            missed.append(pill)
    
    return missed

def get_current_pills():
    """Get pills that should be taken right now"""
    day = get_day_of_week()
    pills = get_pill_status_for_day(day)
    current_time = get_current_time()
    
    current = []
    for pill in pills:
        if not pill['taken'] and pill['time'] == current_time:
            current.append(pill)
    
    return current
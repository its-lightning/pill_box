# pill_tracker.py - Pill tracking logic
from data_manager import data_manager
from time_utils import get_day_of_week, get_time_str, get_week_key

class PillTracker:
    def __init__(self):
        self.data_manager = data_manager
    
    def get_pills_for_day(self, day):
        """Get all pills scheduled for a day"""
        return [p for p in self.data_manager.get_pills() if day in p['days']]
    
    def get_pills_with_status(self, day):
        """Get pills with taken status for today"""
        week = get_week_key()
        self.data_manager.cleanup_old_weeks(week)
        
        pills = self.get_pills_for_day(day)
        for pill in pills:
            pill['taken'] = self.data_manager.is_taken(pill['id'], week, day)
        return pills
    
    def get_week_overview(self):
        """Get weekly pill statistics"""
        week = get_week_key()
        stats = []
        for day in range(7):
            day_pills = self.get_pills_for_day(day)
            taken = sum(1 for p in day_pills if self.data_manager.is_taken(p['id'], week, day))
            stats.append({'day': day, 'taken': taken, 'total': len(day_pills)})
        return stats
    
    def get_current_pills(self):
        """Get pills to take right now"""
        day = get_day_of_week()
        time = get_time_str()
        pills = self.get_pills_with_status(day)
        return [p for p in pills if not p['taken'] and p['time'] == time]
    
    def get_missed_pills(self):
        """Get overdue pills for today"""
        day = get_day_of_week()
        time = get_time_str()
        pills = self.get_pills_with_status(day)
        return [p for p in pills if not p['taken'] and p['time'] < time]
    
    def mark_taken(self, pill_id):
        day = get_day_of_week()
        week = get_week_key()
        self.data_manager.mark_taken(pill_id, week, day)

# Create global instance
pill_tracker = PillTracker()
"""
Attendance Calculation Engine & Analytics Utilities
"""

import math
from datetime import datetime

def calculate_student_stats(records, student_id=None):
    """
    Calculates attendance stats for a set of records (optionally filtered by student_id).
    
    Formula:
      Effective Present = Present + (0.5 * Late)
      Valid Total = Total - Excused (Leaves)
      Percentage = (Effective Present / Valid Total) * 100
    """
    if student_id:
        filtered = [r for r in records if r.get('student_id') == student_id or r.get('studentId') == student_id]
    else:
        filtered = list(records)

    present = 0
    absent = 0
    late = 0
    excused = 0

    for r in filtered:
        status = r.get('status', '').lower()
        if status == 'present':
            present += 1
        elif status == 'absent':
            absent += 1
        elif status == 'late':
            late += 1
        elif status in ('excused', 'leave'):
            excused += 1

    total = len(filtered)
    valid_total = max(1, total - excused)
    effective_present = present + (late * 0.5)

    if total == 0:
        percentage = 100.0
    else:
        percentage = min(100.0, round((effective_present / valid_total) * 100, 1))

    if percentage >= 85:
        badge = 'success'
    elif percentage >= 75:
        badge = 'warning'
    else:
        badge = 'danger'

    return {
        'total': total,
        'present': present,
        'absent': absent,
        'late': late,
        'excused': excused,
        'effective_present': effective_present,
        'percentage': percentage,
        'badge': badge
    }

def calculate_required_classes(total_sessions, effective_present, target_percentage=75.0):
    """
    Calculates required consecutive present classes to reach target attendance percentage.
    """
    target_ratio = target_percentage / 100.0
    current_ratio = effective_present / total_sessions if total_sessions > 0 else 1.0

    if current_ratio >= target_ratio:
        return 0

    if target_ratio >= 1.0:
        return float('inf')

    required = math.ceil((target_ratio * total_sessions - effective_present) / (1.0 - target_ratio))
    return max(0, required)

def format_date_str(date_str):
    """Formats YYYY-MM-DD string into human friendly date e.g. 'Wed, Jul 29, 2026'"""
    if not date_str:
        return ''
    try:
        dt = datetime.strptime(date_str, '%Y-%m-%d')
        return dt.strftime('%a, %b %d, %Y')
    except ValueError:
        return date_str

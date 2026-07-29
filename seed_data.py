"""
Database Seeder Script for Python Attendance Tracker
"""

import random
from datetime import datetime, timedelta
from database import init_db, add_or_update_student, save_attendance_batch, get_all_students

INITIAL_STUDENTS = [
    {
        'id': 'std_1',
        'roll_no': '101',
        'name': 'Alex Mercer',
        'grade': 'Grade 10-A',
        'email': 'alex.m@school.edu',
        'gender': 'Male',
        'avatar': 'https://images.unsplash.com/photo-1534528741775-53994a69daeb?auto=format&fit=crop&q=80&w=250'
    },
    {
        'id': 'std_2',
        'roll_no': '102',
        'name': 'Sophia Chen',
        'grade': 'Grade 10-A',
        'email': 'sophia.c@school.edu',
        'gender': 'Female',
        'avatar': 'https://images.unsplash.com/photo-1517841905240-472988babdf9?auto=format&fit=crop&q=80&w=250'
    },
    {
        'id': 'std_3',
        'roll_no': '103',
        'name': 'Marcus Vance',
        'grade': 'Grade 10-A',
        'email': 'marcus.v@school.edu',
        'gender': 'Male',
        'avatar': 'https://images.unsplash.com/photo-1507003211169-0a1dd7228f2d?auto=format&fit=crop&q=80&w=250'
    },
    {
        'id': 'std_4',
        'roll_no': '104',
        'name': 'Emma Watson',
        'grade': 'Grade 10-B',
        'email': 'emma.w@school.edu',
        'gender': 'Female',
        'avatar': 'https://images.unsplash.com/photo-1494790108377-be9c29b29330?auto=format&fit=crop&q=80&w=250'
    },
    {
        'id': 'std_5',
        'roll_no': '105',
        'name': 'Liam Gallagher',
        'grade': 'Grade 10-B',
        'email': 'liam.g@school.edu',
        'gender': 'Male',
        'avatar': 'https://images.unsplash.com/photo-1500648767791-00dcc994a43e?auto=format&fit=crop&q=80&w=250'
    },
    {
        'id': 'std_6',
        'roll_no': '106',
        'name': 'Olivia Martinez',
        'grade': 'Grade 11-A',
        'email': 'olivia.m@school.edu',
        'gender': 'Female',
        'avatar': 'https://images.unsplash.com/photo-1524504388940-b1c1722653e1?auto=format&fit=crop&q=80&w=250'
    },
    {
        'id': 'std_7',
        'roll_no': '107',
        'name': 'Ethan Hunt',
        'grade': 'Grade 11-A',
        'email': 'ethan.h@school.edu',
        'gender': 'Male',
        'avatar': 'https://images.unsplash.com/photo-1539571696357-5a69c17a67c6?auto=format&fit=crop&q=80&w=250'
    },
    {
        'id': 'std_8',
        'roll_no': '108',
        'name': 'Ava Davis',
        'grade': 'Grade 12-A',
        'email': 'ava.d@school.edu',
        'gender': 'Female',
        'avatar': 'https://images.unsplash.com/photo-1517841905240-472988babdf9?auto=format&fit=crop&q=80&w=250'
    },
    {
        'id': 'std_9',
        'roll_no': '109',
        'name': 'Noah Sharma',
        'grade': 'Grade 12-A',
        'email': 'noah.s@school.edu',
        'gender': 'Male',
        'avatar': 'https://images.unsplash.com/photo-1506794778202-cad84cf45f1d?auto=format&fit=crop&q=80&w=250'
    },
    {
        'id': 'std_10',
        'roll_no': '110',
        'name': 'Isabella Taylor',
        'grade': 'Grade 12-A',
        'email': 'isabella.t@school.edu',
        'gender': 'Female',
        'avatar': 'https://images.unsplash.com/photo-1544005313-94ddf0286df2?auto=format&fit=crop&q=80&w=250'
    }
]

def seed_database(force=False):
    init_db()
    existing = get_all_students()
    if existing and not force:
        print("Database already populated.")
        return

    print("Seeding database with sample students and attendance history...")
    for s in INITIAL_STUDENTS:
        add_or_update_student(s)

    # Generate 12 days of past attendance
    records = []
    today = datetime.now()

    for days_ago in range(12, 0, -1):
        date_str = (today - timedelta(days=days_ago)).strftime('%Y-%m-%d')
        for s in INITIAL_STUDENTS:
            sid = s['id']
            # Marcus Vance (std_3) has lower attendance
            if sid == 'std_3':
                r = random.random()
                status = 'absent' if r < 0.5 else ('late' if r < 0.7 else 'present')
            # Liam Gallagher (std_5) borderline
            elif sid == 'std_5':
                r = random.random()
                status = 'absent' if r < 0.3 else ('late' if r < 0.5 else 'present')
            else:
                r = random.random()
                status = 'absent' if r < 0.08 else ('late' if r < 0.15 else ('excused' if r < 0.18 else 'present'))

            records.append({
                'id': f'att_{date_str}_{sid}',
                'student_id': sid,
                'date': date_str,
                'status': status,
                'remarks': 'Medical note' if status == 'excused' else ('Traffic delay' if status == 'late' else '')
            })

    save_attendance_batch(records)
    print("Database seeding completed successfully.")

if __name__ == '__main__':
    seed_database(force=True)

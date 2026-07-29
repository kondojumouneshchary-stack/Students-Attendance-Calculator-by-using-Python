"""
SQLite Database Access Layer
"""

import sqlite3
import os

DB_PATH = os.path.join(os.path.dirname(__file__), 'attendance.db')

def get_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    with get_connection() as conn:
        cursor = conn.cursor()
        
        # Students table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS students (
                id TEXT PRIMARY KEY,
                roll_no TEXT NOT NULL,
                name TEXT NOT NULL,
                grade TEXT NOT NULL,
                email TEXT,
                gender TEXT,
                avatar TEXT
            )
        ''')

        # Attendance table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS attendance (
                id TEXT PRIMARY KEY,
                student_id TEXT NOT NULL,
                date TEXT NOT NULL,
                status TEXT NOT NULL,
                remarks TEXT,
                FOREIGN KEY(student_id) REFERENCES students(id) ON DELETE CASCADE
            )
        ''')

        # Settings table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS settings (
                key TEXT PRIMARY KEY,
                value TEXT NOT NULL
            )
        ''')

        conn.commit()

def get_all_students():
    with get_connection() as conn:
        cursor = conn.cursor()
        cursor.execute('SELECT * FROM students ORDER BY roll_no ASC')
        rows = cursor.fetchall()
        return [dict(row) for row in rows]

def add_or_update_student(student_data):
    with get_connection() as conn:
        cursor = conn.cursor()
        cursor.execute('''
            INSERT INTO students (id, roll_no, name, grade, email, gender, avatar)
            VALUES (?, ?, ?, ?, ?, ?, ?)
            ON CONFLICT(id) DO UPDATE SET
                roll_no=excluded.roll_no,
                name=excluded.name,
                grade=excluded.grade,
                email=excluded.email,
                gender=excluded.gender,
                avatar=excluded.avatar
        ''', (
            student_data['id'],
            student_data['roll_no'],
            student_data['name'],
            student_data['grade'],
            student_data.get('email', ''),
            student_data.get('gender', 'Male'),
            student_data.get('avatar', '')
        ))
        conn.commit()

def delete_student(student_id):
    with get_connection() as conn:
        cursor = conn.cursor()
        cursor.execute('DELETE FROM attendance WHERE student_id = ?', (student_id,))
        cursor.execute('DELETE FROM students WHERE id = ?', (student_id,))
        conn.commit()

def get_all_attendance(date=None, grade=None):
    with get_connection() as conn:
        cursor = conn.cursor()
        query = 'SELECT a.*, s.name as student_name, s.roll_no, s.grade FROM attendance a JOIN students s ON a.student_id = s.id'
        params = []
        conditions = []

        if date:
            conditions.append('a.date = ?')
            params.append(date)
        if grade:
            conditions.append('s.grade = ?')
            params.append(grade)

        if conditions:
            query += ' WHERE ' + ' AND '.join(conditions)

        query += ' ORDER BY a.date DESC'
        cursor.execute(query, params)
        rows = cursor.fetchall()
        return [dict(row) for row in rows]

def save_attendance_batch(records):
    with get_connection() as conn:
        cursor = conn.cursor()
        for r in records:
            cursor.execute('''
                INSERT INTO attendance (id, student_id, date, status, remarks)
                VALUES (?, ?, ?, ?, ?)
                ON CONFLICT(id) DO UPDATE SET
                    status=excluded.status,
                    remarks=excluded.remarks
            ''', (
                r['id'],
                r['student_id'],
                r['date'],
                r['status'],
                r.get('remarks', '')
            ))
        conn.commit()

def delete_attendance_record(record_id):
    with get_connection() as conn:
        cursor = conn.cursor()
        cursor.execute('DELETE FROM attendance WHERE id = ?', (record_id,))
        conn.commit()

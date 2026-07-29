"""
Flask Backend Web Application for Attendify Pro (Python Edition)
"""

import io
import csv
from datetime import datetime
from flask import Flask, render_template, jsonify, request, Response

from database import (
    init_db, 
    get_all_students, 
    add_or_update_student, 
    delete_student, 
    get_all_attendance, 
    save_attendance_batch,
    delete_attendance_record
)
from attendance_calculator import (
    calculate_student_stats, 
    calculate_required_classes, 
    format_date_str
)
from seed_data import seed_database

app = Flask(__name__)

# Ensure DB is seeded on app startup
@app.before_request
def startup():
    if not getattr(app, '_db_initialized', False):
        init_db()
        students = get_all_students()
        if not students:
            seed_database(force=True)
        app._db_initialized = True

@app.route('/')
def index():
    return render_template('index.html')

# Dashboard API endpoint
@app.route('/api/dashboard')
def get_dashboard():
    threshold = float(request.args.get('threshold', 75.0))
    students = get_all_students()
    attendance = get_all_attendance()
    today_str = datetime.now().strftime('%Y-%m-%d')

    overall_stats = calculate_student_stats(attendance)
    today_records = [r for r in attendance if r['date'] == today_str]

    today_summary = {
        'present': sum(1 for r in today_records if r['status'] == 'present'),
        'absent': sum(1 for r in today_records if r['status'] == 'absent'),
        'late': sum(1 for r in today_records if r['status'] == 'late'),
        'total_marked': len(today_records)
    }

    # Per student stats & at-risk detection
    student_stats_list = []
    at_risk_list = []

    for s in students:
        stats = calculate_student_stats(attendance, s['id'])
        req_classes = calculate_required_classes(stats['total'], stats['effective_present'], threshold)
        is_at_risk = stats['percentage'] < threshold

        item = {
            'student': s,
            'stats': stats,
            'required_classes': req_classes,
            'is_at_risk': is_at_risk
        }
        student_stats_list.append(item)
        if is_at_risk:
            at_risk_list.append(item)

    # Grade level breakdown
    grades = sorted(list(set(s['grade'] for s in students)))
    grade_breakdown = []

    for grade in grades:
        g_students = [s for s in students if s['grade'] == grade]
        g_student_ids = [s['id'] for s in g_students]
        g_attendance = [r for r in attendance if r['student_id'] in g_student_ids]
        g_stats = calculate_student_stats(g_attendance)

        grade_breakdown.append({
            'grade': grade,
            'student_count': len(g_students),
            'stats': g_stats
        })

    return jsonify({
        'total_students': len(students),
        'overall_stats': overall_stats,
        'today_summary': today_summary,
        'at_risk_count': len(at_risk_list),
        'at_risk_list': at_risk_list,
        'grade_breakdown': grade_breakdown,
        'threshold': threshold
    })

# Students CRUD endpoints
@app.route('/api/students', methods=['GET', 'POST'])
def manage_students():
    if request.method == 'GET':
        students = get_all_students()
        attendance = get_all_attendance()
        result = []
        for s in students:
            stats = calculate_student_stats(attendance, s['id'])
            result.append({
                **s,
                'stats': stats
            })
        return jsonify(result)

    elif request.method == 'POST':
        data = request.json
        if not data.get('id'):
            data['id'] = f"std_{int(datetime.now().timestamp()*1000)}"
        add_or_update_student(data)
        return jsonify({'status': 'success', 'student': data})

@app.route('/api/students/<student_id>', methods=['DELETE'])
def remove_student(student_id):
    delete_student(student_id)
    return jsonify({'status': 'success'})

# Attendance CRUD endpoints
@app.route('/api/attendance', methods=['GET', 'POST'])
def manage_attendance():
    if request.method == 'GET':
        date_param = request.args.get('date')
        grade_param = request.args.get('grade')
        records = get_all_attendance(date=date_param, grade=grade_param)
        return jsonify(records)

    elif request.method == 'POST':
        records = request.json
        save_attendance_batch(records)
        return jsonify({'status': 'success', 'count': len(records)})

@app.route('/api/attendance/<record_id>', methods=['DELETE'])
def remove_attendance_record(record_id):
    delete_attendance_record(record_id)
    return jsonify({'status': 'success'})

# Forecast endpoint
@app.route('/api/forecast', methods=['POST'])
def calculate_forecast():
    data = request.json
    total = float(data.get('total_sessions', 20))
    present = float(data.get('present_sessions', 14))
    target = float(data.get('target_percentage', 75))

    curr_pct = round((present / total * 100), 1) if total > 0 else 100.0
    req_classes = calculate_required_classes(total, present, target)

    return jsonify({
        'current_percentage': curr_pct,
        'required_classes': req_classes,
        'is_on_target': curr_pct >= target
    })

# Export CSV stream endpoint
@app.route('/api/export/csv')
def export_csv():
    report_type = request.args.get('type', 'summary')
    students = get_all_students()
    attendance = get_all_attendance()
    threshold = float(request.args.get('threshold', 75.0))

    output = io.StringIO()
    writer = csv.writer(output)

    if report_type == 'summary':
        writer.writerow(['Roll No', 'Student Name', 'Grade', 'Email', 'Total Sessions', 'Present', 'Absent', 'Late', 'Leave', 'Attendance %', 'Status'])
        for s in students:
            stats = calculate_student_stats(attendance, s['id'])
            writer.writerow([
                s['roll_no'],
                s['name'],
                s['grade'],
                s['email'],
                stats['total'],
                stats['present'],
                stats['absent'],
                stats['late'],
                stats['excused'],
                f"{stats['percentage']}%",
                'Healthy' if stats['percentage'] >= threshold else 'At-Risk'
            ])
        filename = "Student_Attendance_Summary_Report.csv"
    else:
        writer.writerow(['Date', 'Roll No', 'Student Name', 'Grade', 'Status', 'Remarks'])
        for r in attendance:
            writer.writerow([
                r['date'],
                r.get('roll_no', 'N/A'),
                r.get('student_name', 'Unknown'),
                r.get('grade', 'N/A'),
                r['status'],
                r.get('remarks', '')
            ])
        filename = "Detailed_Attendance_Logs.csv"

    output.seek(0)
    return Response(
        output.getvalue(),
        mimetype="text/csv",
        headers={"Content-disposition": f"attachment; filename={filename}"}
    )

# Reset DB endpoint
@app.route('/api/reset', methods=['POST'])
def reset_db():
    seed_database(force=True)
    return jsonify({'status': 'success'})

if __name__ == '__main__':
    print("Starting Attendify Pro Python Application on http://localhost:5000")
    app.run(host='0.0.0.0', port=5000, debug=True)

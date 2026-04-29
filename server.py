from flask import Flask, request, jsonify, render_template, send_file, render_template_string
import sqlite3
from datetime import datetime, timedelta
import csv
import io
import threading
import serial

app = Flask(__name__)
DB  = 'attendance.db'

# --- CONFIGURATION ---
SERIAL_PORT = 'COM9' 
BAUD_RATE = 9600
attendance_active = False
current_subject   = "General"

def get_db():
    conn = sqlite3.connect(DB, check_same_thread=False)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    conn = get_db()
    conn.execute('''CREATE TABLE IF NOT EXISTS attendance (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        student_id TEXT, name TEXT, branch TEXT, year TEXT,
        subject TEXT, timestamp TEXT, date TEXT
    )''')
    conn.execute('''CREATE TABLE IF NOT EXISTS students (
        student_id TEXT UNIQUE, name TEXT, branch TEXT, year TEXT, email TEXT
    )''')
    conn.execute('''CREATE TABLE IF NOT EXISTS subjects (name TEXT UNIQUE)''')
    
    default_students = [
        ('1', 'Devansh Sharma', 'CSE', '1st', 'devansh@college.edu'),
        ('2', 'Tejas', 'CSE', '1st', 'tejas@college.edu'),
        ('3', 'Raj', 'CSE', '1st', 'raj@college.edu')
    ]
    conn.executemany('INSERT OR IGNORE INTO students (student_id, name, branch, year, email) VALUES (?,?,?,?,?)', default_students)
    for s in ["Mathematics", "Physics", "Chemistry", "Computer Science", "General"]:
        conn.execute('INSERT OR IGNORE INTO subjects (name) VALUES (?)', (s,))
    conn.commit()
    conn.close()

# ── USB LISTENER ───────────────────────────────────────────
def usb_listener():
    print(f"📡 USB Listener active on {SERIAL_PORT}...")
    try:
        ser = serial.Serial(SERIAL_PORT, BAUD_RATE, timeout=1)
        while True:
            if ser.in_waiting > 0:
                line = ser.readline().decode('utf-8', errors='ignore').strip().replace(" ", "")
                if line.startswith("USB_MARK:") and attendance_active:
                    sid = line.split(':')[1]
                    conn = get_db()
                    student = conn.execute('SELECT * FROM students WHERE student_id=?', (sid,)).fetchone()
                    if student:
                        now = datetime.now()
                        ts, date = now.strftime('%Y-%m-%d %H:%M:%S'), now.strftime('%Y-%m-%d')
                        dup = conn.execute('SELECT id FROM attendance WHERE student_id=? AND date=? AND subject=?', 
                                         (sid, date, current_subject)).fetchone()
                        if not dup:
                            conn.execute('INSERT INTO attendance (student_id, name, branch, year, subject, timestamp, date) VALUES (?,?,?,?,?,?,?)',
                                         (sid, student['name'], student['branch'], student['year'], current_subject, ts, date))
                            conn.commit()
                            print(f"✅ USB SUCCESS: {student['name']} marked present!")
                    conn.close()
    except Exception as e:
        print(f"❌ USB Error: {e}")

# ── DASHBOARD ──────────────────────────────────────────────
@app.route('/')
def dashboard():
    conn = get_db()
    today = datetime.now().strftime('%Y-%m-%d')
    today_records = conn.execute('SELECT * FROM attendance WHERE date=? ORDER BY timestamp DESC', (today,)).fetchall()
    present_count = conn.execute('SELECT COUNT(*) FROM attendance WHERE date=? AND subject=?', (today, current_subject)).fetchone()[0] if attendance_active else "N/A"
    
    labels, counts = [], []
    for i in range(6, -1, -1):
        d = (datetime.now() - timedelta(days=i)).strftime('%Y-%m-%d')
        labels.append(d[5:]); counts.append(conn.execute('SELECT COUNT(*) FROM attendance WHERE date=?', (d,)).fetchone()[0])
    
    all_subjects = [r['name'] for r in conn.execute('SELECT name FROM subjects ORDER BY name').fetchall()]
    total_students = conn.execute('SELECT COUNT(*) FROM students').fetchone()[0]
    subject_stats = conn.execute('SELECT subject, COUNT(*) as cnt FROM attendance WHERE date=? GROUP BY subject', (today,)).fetchall()
    conn.close()
    return render_template('dashboard.html', today_records=today_records, total_today=present_count, total_students=total_students, 
                           today=today, labels=labels, counts=counts, subjects=all_subjects, 
                           attendance_active=attendance_active, current_subject=current_subject, subject_data=subject_stats)

# ── EXPORT CSV (Multiple Routes to prevent 404) ────────────
@app.route('/export_csv')
@app.route('/export/csv')
@app.route('/export')
def export_csv():
    conn = get_db()
    recs = conn.execute('SELECT * FROM attendance ORDER BY timestamp DESC').fetchall()
    conn.close()
    output = io.StringIO()
    writer = csv.writer(output)
    writer.writerow(['ID', 'Student ID', 'Name', 'Branch', 'Year', 'Subject', 'Timestamp', 'Date'])
    for r in recs:
        writer.writerow([r['id'], r['student_id'], r['name'], r['branch'], r['year'], r['subject'], r['timestamp'], r['date']])
    output.seek(0)
    return send_file(io.BytesIO(output.getvalue().encode()), mimetype='text/csv', download_name='attendance.csv', as_attachment=True)

# ── EXPORT PDF ─────────────────────────────────────────────
@app.route('/export_pdf')
@app.route('/export/pdf')
def export_pdf():
    conn = get_db()
    recs = [dict(r) for r in conn.execute('SELECT * FROM attendance ORDER BY timestamp DESC').fetchall()]
    conn.close()
    html_template = """
    <html><head><style>body{font-family:sans-serif;padding:40px;} table{width:100%;border-collapse:collapse;margin-top:20px;} th,td{border:1px solid #ddd;padding:10px;text-align:left;} th{background:#f4f4f4;}</style></head>
    <body onload="window.print()"><h2>SmartAttend Report</h2><p>Generated: {{ date }}</p>
    <table><tr><th>ID</th><th>Name</th><th>Subject</th><th>Timestamp</th></tr>
    {% for r in records %}<tr><td>{{r.student_id}}</td><td>{{r.name}}</td><td>{{r.subject}}</td><td>{{r.timestamp}}</td></tr>{% endfor %}
    </table></body></html>"""
    return render_template_string(html_template, records=recs, date=datetime.now().strftime('%Y-%m-%d %H:%M'))

# ── MANAGEMENT ROUTES ──────────────────────────────────────
@app.route('/students', methods=['GET', 'POST'])
def students():
    conn = get_db()
    if request.method == 'POST':
        if request.form.get('action') == 'add':
            conn.execute('INSERT OR IGNORE INTO students VALUES (?,?,?,?,?)', (request.form['student_id'], request.form['name'], request.form['branch'], request.form['year'], request.form.get('email', '')))
        elif request.form.get('action') == 'delete':
            conn.execute('DELETE FROM students WHERE student_id=?', (request.form['student_id'],))
        conn.commit()
    all_students = conn.execute('SELECT * FROM students ORDER BY name').fetchall()
    conn.close()
    return render_template('students.html', students=all_students)

@app.route('/subjects', methods=['GET', 'POST'])
def subjects():
    conn = get_db()
    if request.method == 'POST':
        action, name = request.form.get('action'), request.form.get('name', '').strip()
        if action == 'add' and name: conn.execute('INSERT OR IGNORE INTO subjects VALUES (?)', (name,))
        elif action == 'delete' and name: conn.execute('DELETE FROM subjects WHERE name=?', (name,))
        conn.commit()
    all_subs = conn.execute('SELECT * FROM subjects ORDER BY name').fetchall()
    conn.close()
    return render_template('subjects.html', subjects=all_subs)

@app.route('/records')
def records_page():
    conn = get_db(); recs = conn.execute('SELECT * FROM attendance ORDER BY timestamp DESC LIMIT 500').fetchall(); conn.close()
    return render_template('records.html', records=recs)

@app.route('/report')
def report_page():
    conn = get_db(); studs = conn.execute('SELECT * FROM students').fetchall(); subjects = [s['name'] for s in conn.execute('SELECT name FROM subjects').fetchall()]
    report_data = []
    for s in studs:
        row = {'name': s['name'], 'branch': s['branch'], 'year': s['year'], 'subjects': {}}
        for sub in subjects:
            total = conn.execute('SELECT COUNT(DISTINCT date) FROM attendance WHERE subject=?', (sub,)).fetchone()[0] or 1
            present = conn.execute('SELECT COUNT(*) FROM attendance WHERE student_id=? AND subject=?', (s['student_id'], sub)).fetchone()[0]
            row['subjects'][sub] = {'present': present, 'total': total, 'pct': round(present/total*100, 1)}
        report_data.append(row)
    conn.close(); return render_template('report.html', report_data=report_data, subject_list=subjects)

@app.route('/toggle', methods=['POST'])
def toggle():
    global attendance_active, current_subject
    attendance_active = (request.form.get('action') == 'on'); current_subject = request.form.get('subject', 'General')
    return jsonify({"status": "active" if attendance_active else "inactive"})

@app.route('/status')
def status():
    return jsonify({"active": attendance_active, "subject": current_subject})

if __name__ == '__main__':
    init_db()
    threading.Thread(target=usb_listener, daemon=True).start()
    app.run(host='0.0.0.0', port=5000, debug=False)
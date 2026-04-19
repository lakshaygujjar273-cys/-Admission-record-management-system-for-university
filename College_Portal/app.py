"""
EduNexus — College Student Portal
Flask Backend  |  sqlite3 (stdlib)  |  Binary Search
"""

from flask import Flask, request, jsonify, session, send_from_directory
from werkzeug.security import generate_password_hash, check_password_hash
from functools import wraps
import sqlite3, pathlib

app = Flask(__name__, static_folder='static', template_folder='templates')
app.secret_key = 'edunexus_portal_secret_key_2024'

DB_PATH = pathlib.Path(__file__).parent / 'college_portal.db'


# ─────────────────────────────────────────────
#  DATABASE HELPERS
# ─────────────────────────────────────────────

def get_db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    conn = get_db()
    c = conn.cursor()

    c.execute('''CREATE TABLE IF NOT EXISTS admins (
        id       INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT UNIQUE NOT NULL,
        password TEXT NOT NULL,
        name     TEXT NOT NULL
    )''')

    c.execute('''CREATE TABLE IF NOT EXISTS students (
        id             INTEGER PRIMARY KEY AUTOINCREMENT,
        name           TEXT NOT NULL,
        student_id     TEXT UNIQUE NOT NULL,
        course         TEXT NOT NULL,
        admission_year INTEGER NOT NULL,
        passout_year   INTEGER NOT NULL,
        sgpa           REAL NOT NULL,
        email          TEXT,
        phone          TEXT
    )''')

    # Seed admin
    existing = c.execute('SELECT id FROM admins WHERE username=?', ('admin',)).fetchone()
    if not existing:
        c.execute(
            'INSERT INTO admins (username, password, name) VALUES (?,?,?)',
            ('admin', generate_password_hash('admin123'), 'Admin')
        )

    # Seed demo students
    demo_students = [
        ('Rahul Sharma',  'B.Tech CSE', 2022, 2026, 8.5,  'rahul.sharma@edunexus.edu',  '9876543210'),
        ('Priya Patel',   'B.Tech ECE', 2021, 2025, 9.1,  'priya.patel@edunexus.edu',   '9876543211'),
        ('Arjun Mehta',   'B.Tech ME',  2023, 2027, 7.8,  'arjun.mehta@edunexus.edu',   '9876543212'),
        ('Sneha Verma',   'BCA',        2022, 2025, 8.2,  'sneha.verma@edunexus.edu',   '9876543213'),
        ('Kiran Rao',     'MBA',        2023, 2025, 7.5,  'kiran.rao@edunexus.edu',     '9876543214'),
        ('Amit Singh',    'B.Tech CSE', 2021, 2025, 9.4,  'amit.singh@edunexus.edu',    '9876543215'),
        ('Divya Nair',    'B.Sc Math',  2022, 2025, 8.7,  'divya.nair@edunexus.edu',    '9876543216'),
        ('Rohan Gupta',   'B.Tech IT',  2023, 2027, 6.9,  'rohan.gupta@edunexus.edu',   '9876543217'),
    ]

    for i, (name, course, adm, pss, sgpa, email, phone) in enumerate(demo_students, 1):
        exists = c.execute('SELECT id FROM students WHERE name=?', (name,)).fetchone()
        if not exists:
            c.execute(
                'INSERT INTO students (name,student_id,course,admission_year,passout_year,sgpa,email,phone) VALUES (?,?,?,?,?,?,?,?)',
                (name, f'STU{i:04d}', course, adm, pss, sgpa, email, phone)
            )

    conn.commit()
    conn.close()
    print('  Database initialized — 8 demo students loaded')
    print('  Login: admin / admin123')
    print('  Running at http://localhost:5000')


def row_to_dict(row):
    return {
        'id':             row['id'],
        'name':           row['name'],
        'student_id':     row['student_id'],
        'course':         row['course'],
        'admission_year': row['admission_year'],
        'passout_year':   row['passout_year'],
        'sgpa':           row['sgpa'],
        'email':          row['email'] or '',
        'phone':          row['phone'] or '',
    }


# ─────────────────────────────────────────────
#  BINARY SEARCH IMPLEMENTATION
# ─────────────────────────────────────────────

def binary_search_by_name(students: list, target: str) -> list:
    """
    Binary Search on student list by name.

    Algorithm:
      1. Sort the list lexicographically by lowercase name.
      2. Binary search for the first index where name starts with target.
      3. Expand leftward and rightward to collect all prefix matches.

    Time Complexity: O(n log n) sort + O(log n) search
    """
    target = target.strip().lower()
    if not students or not target:
        return []

    # Step 1 -- sort by lowercase name
    sorted_list = sorted(students, key=lambda s: s['name'].lower())

    n = len(sorted_list)
    lo, hi = 0, n - 1
    first_pos = -1

    # Step 2 -- binary search: find leftmost index where name starts with target
    while lo <= hi:
        mid = (lo + hi) // 2
        mid_name = sorted_list[mid]['name'].lower()

        if mid_name.startswith(target):
            first_pos = mid
            hi = mid - 1           # keep searching left for first occurrence
        elif mid_name < target:
            lo = mid + 1
        else:
            hi = mid - 1

    # No prefix match: fall back to substring scan
    if first_pos == -1:
        return [s for s in sorted_list if target in s['name'].lower()]

    # Step 3 -- expand around first_pos
    results = []
    i = first_pos
    while i < n and sorted_list[i]['name'].lower().startswith(target):
        results.append(sorted_list[i])
        i += 1
    i = first_pos - 1
    while i >= 0 and sorted_list[i]['name'].lower().startswith(target):
        results.insert(0, sorted_list[i])
        i -= 1

    return results


def binary_search_by_sgpa(students: list, target: float, tolerance: float = 0.5) -> list:
    """
    Binary Search on student list by SGPA.

    Algorithm:
      1. Sort the list by sgpa (ascending).
      2. Binary search for the leftmost index >= (target - tolerance).
      3. Collect all students up to (target + tolerance).

    Time Complexity: O(n log n) sort + O(log n) search
    """
    if not students:
        return []

    lo_bound = target - tolerance
    hi_bound = target + tolerance

    # Step 1 -- sort by sgpa
    sorted_list = sorted(students, key=lambda s: s['sgpa'])

    n = len(sorted_list)
    lo, hi = 0, n - 1
    start = n  # default beyond end

    # Step 2 -- binary search for first sgpa >= lo_bound
    while lo <= hi:
        mid = (lo + hi) // 2
        if sorted_list[mid]['sgpa'] >= lo_bound:
            start = mid
            hi = mid - 1
        else:
            lo = mid + 1

    # Step 3 -- collect range
    results = []
    i = start
    while i < n and sorted_list[i]['sgpa'] <= hi_bound:
        results.append(sorted_list[i])
        i += 1

    return results


# ─────────────────────────────────────────────
#  AUTH DECORATOR
# ─────────────────────────────────────────────

def login_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        if 'admin_id' not in session:
            return jsonify({'error': 'Unauthorized'}), 401
        return f(*args, **kwargs)
    return decorated


# ─────────────────────────────────────────────
#  PAGE ROUTES
# ─────────────────────────────────────────────

@app.route('/')
def index():
    return send_from_directory('templates', 'index.html')

@app.route('/dashboard')
def dashboard():
    return send_from_directory('templates', 'dashboard.html')


# ─────────────────────────────────────────────
#  AUTH API
# ─────────────────────────────────────────────

@app.route('/api/login', methods=['POST'])
def login():
    data     = request.get_json() or {}
    username = (data.get('username') or '').strip()
    password = (data.get('password') or '').strip()

    if not username or not password:
        return jsonify({'error': 'Username and password are required'}), 400

    conn  = get_db()
    admin = conn.execute('SELECT * FROM admins WHERE username=?', (username,)).fetchone()
    conn.close()

    if not admin or not check_password_hash(admin['password'], password):
        return jsonify({'error': 'Invalid username or password'}), 401

    session['admin_id']   = admin['id']
    session['admin_name'] = admin['name']
    return jsonify({'message': 'Login successful', 'name': admin['name']}), 200


@app.route('/api/logout', methods=['POST'])
def logout():
    session.clear()
    return jsonify({'message': 'Logged out successfully'}), 200


@app.route('/api/me')
@login_required
def me():
    return jsonify({'id': session['admin_id'], 'name': session['admin_name']}), 200


# ─────────────────────────────────────────────
#  STUDENTS API
# ─────────────────────────────────────────────

@app.route('/api/students', methods=['GET'])
@login_required
def get_students():
    conn = get_db()
    rows = conn.execute('SELECT * FROM students ORDER BY id DESC').fetchall()
    conn.close()
    return jsonify([row_to_dict(r) for r in rows]), 200


@app.route('/api/students', methods=['POST'])
@login_required
def add_student():
    data = request.get_json() or {}

    name           = (data.get('name') or '').strip()
    course         = (data.get('course') or '').strip()
    admission_year = data.get('admission_year')
    passout_year   = data.get('passout_year')
    sgpa           = data.get('sgpa')
    email          = (data.get('email') or '').strip() or None
    phone          = (data.get('phone') or '').strip() or None

    if not all([name, course, admission_year, passout_year, sgpa is not None]):
        return jsonify({'error': 'Name, course, years, and SGPA are required'}), 400

    try:
        admission_year = int(admission_year)
        passout_year   = int(passout_year)
        sgpa           = float(sgpa)
    except (ValueError, TypeError):
        return jsonify({'error': 'Invalid numeric values'}), 400

    if not (0.0 <= sgpa <= 10.0):
        return jsonify({'error': 'SGPA must be between 0.0 and 10.0'}), 400

    if passout_year <= admission_year:
        return jsonify({'error': 'Passout year must be after admission year'}), 400

    conn = get_db()
    try:
        last = conn.execute('SELECT MAX(id) as mid FROM students').fetchone()
        next_id = (last['mid'] or 0) + 1
        sid = f'STU{next_id:04d}'
        conn.execute(
            'INSERT INTO students (name,student_id,course,admission_year,passout_year,sgpa,email,phone) VALUES (?,?,?,?,?,?,?,?)',
            (name, sid, course, admission_year, passout_year, sgpa, email, phone)
        )
        conn.commit()
        new_row = conn.execute('SELECT * FROM students WHERE student_id=?', (sid,)).fetchone()
        conn.close()
        return jsonify({'message': f'{name} added successfully', 'student': row_to_dict(new_row)}), 201
    except sqlite3.IntegrityError as e:
        conn.close()
        return jsonify({'error': f'Database error: {e}'}), 400


@app.route('/api/students/<int:student_id>', methods=['DELETE'])
@login_required
def delete_student(student_id):
    conn = get_db()
    row  = conn.execute('SELECT * FROM students WHERE id=?', (student_id,)).fetchone()
    if not row:
        conn.close()
        return jsonify({'error': 'Student not found'}), 404
    conn.execute('DELETE FROM students WHERE id=?', (student_id,))
    conn.commit()
    conn.close()
    return jsonify({'message': f'{row["name"]} removed successfully'}), 200


@app.route('/api/students/search')
@login_required
def search_students():
    """Search students using Binary Search algorithm."""
    name_q = (request.args.get('name') or '').strip()
    sgpa_q = (request.args.get('sgpa') or '').strip()

    conn     = get_db()
    all_rows = conn.execute('SELECT * FROM students').fetchall()
    conn.close()
    all_students = [row_to_dict(r) for r in all_rows]

    if name_q:
        results = binary_search_by_name(all_students, name_q)
        return jsonify({
            'results':   results,
            'count':     len(results),
            'algorithm': 'Binary Search by Name',
            'query':     name_q,
        }), 200

    if sgpa_q:
        try:
            target = float(sgpa_q)
        except ValueError:
            return jsonify({'error': 'Invalid SGPA value -- must be a number'}), 400
        results = binary_search_by_sgpa(all_students, target)
        return jsonify({
            'results':   results,
            'count':     len(results),
            'algorithm': 'Binary Search by SGPA',
            'query':     sgpa_q,
        }), 200

    return jsonify({'error': 'Provide ?name= or ?sgpa= query parameter'}), 400


@app.route('/api/dashboard/stats')
@login_required
def dashboard_stats():
    conn     = get_db()
    students = conn.execute('SELECT * FROM students').fetchall()
    conn.close()

    total    = len(students)
    avg_sgpa = round(sum(s['sgpa'] for s in students) / total, 2) if total else 0
    courses  = len(set(s['course'] for s in students))
    top      = max(students, key=lambda s: s['sgpa'], default=None)

    return jsonify({
        'total_students':  total,
        'average_sgpa':    avg_sgpa,
        'courses_offered': courses,
        'top_student':     row_to_dict(top) if top else None,
    }), 200


# ─────────────────────────────────────────────
#  ENTRY POINT
# ─────────────────────────────────────────────

if __name__ == '__main__':
    init_db()
    app.run(debug=True, port=5000)

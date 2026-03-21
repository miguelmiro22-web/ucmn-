from flask import Flask, render_template, request, redirect, session, url_for, jsonify
import sqlite3
import hashlib
import webbrowser
import threading
import os

app = Flask(__name__)
app.secret_key = 'ccs_secret_key'
DB = 'ccs.db'

# ─── INIT DATABASE ─────────────────────────────────────────────────
def init_db():
    conn = sqlite3.connect(DB)
    c = conn.cursor()
    c.execute('''
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            id_number TEXT NOT NULL UNIQUE,
            lastname TEXT NOT NULL,
            firstname TEXT NOT NULL,
            middlename TEXT,
            course TEXT NOT NULL,
            course_level INTEGER NOT NULL,
            email TEXT NOT NULL UNIQUE,
            address TEXT NOT NULL,
            password TEXT NOT NULL,
            remaining_session INTEGER DEFAULT 30,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    c.execute('''
        CREATE TABLE IF NOT EXISTS sitin (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            id_number TEXT NOT NULL,
            purpose TEXT NOT NULL,
            lab TEXT NOT NULL,
            session INTEGER NOT NULL,
            status TEXT DEFAULT 'Active',
            date TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    c.execute('''
        CREATE TABLE IF NOT EXISTS announcements (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            content TEXT NOT NULL,
            date TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    conn.commit()
    conn.close()

def hash_password(password):
    return hashlib.sha256(password.encode()).hexdigest()

def get_db():
    conn = sqlite3.connect(DB)
    conn.row_factory = sqlite3.Row
    return conn

def login_required(f):
    from functools import wraps
    @wraps(f)
    def decorated(*args, **kwargs):
        if 'user_id' not in session:
            return redirect(url_for('home'))
        return f(*args, **kwargs)
    return decorated

def admin_required(f):
    from functools import wraps
    @wraps(f)
    def decorated(*args, **kwargs):
        if session.get('role') != 'admin':
            return redirect(url_for('home'))
        return f(*args, **kwargs)
    return decorated

# ─── HOME ──────────────────────────────────────────────────────────
@app.route('/')
def home():
    return render_template('index.html')

# ─── LOGIN ─────────────────────────────────────────────────────────
@app.route('/login', methods=['POST'])
def login():
    email    = request.form.get('email', '').strip()
    password = request.form.get('password', '').strip()
    error    = None

    # Admin login
    if email == 'admin@ccs.com' and password == 'admin123':
        session['role']      = 'admin'
        session['firstname'] = 'Admin'
        return redirect(url_for('admin_dashboard'))

    conn = get_db()
    user = conn.execute(
        'SELECT * FROM users WHERE email = ?', (email,)
    ).fetchone()
    conn.close()

    if user is None:
        error = 'No account found with that email.'
    elif user['password'] != hash_password(password):
        error = 'Incorrect password.'
    else:
        session['user_id']      = user['id']
        session['firstname']    = user['firstname']
        session['lastname']     = user['lastname']
        session['course']       = user['course']
        session['course_level'] = user['course_level']
        session['id_number']    = user['id_number']
        session['role']         = 'student'
        return redirect(url_for('student_dashboard'))

    return render_template('index.html', login_error=error, show_page='login')

# ─── REGISTER ──────────────────────────────────────────────────────
@app.route('/register', methods=['POST'])
def register():
    id_number    = request.form.get('id_number', '').strip()
    lastname     = request.form.get('lastname', '').strip()
    firstname    = request.form.get('firstname', '').strip()
    middlename   = request.form.get('middlename', '').strip()
    course       = request.form.get('course', '').strip()
    course_level = request.form.get('course_level', '').strip()
    email        = request.form.get('email', '').strip()
    address      = request.form.get('address', '').strip()
    password     = request.form.get('password', '').strip()
    confirm      = request.form.get('confirm', '').strip()
    error        = None

    if not all([id_number, lastname, firstname, course, course_level, email, address, password, confirm]):
        error = 'Please fill in all required fields.'
    elif password != confirm:
        error = 'Passwords do not match.'
    elif len(password) < 8:
        error = 'Password must be at least 8 characters.'
    else:
        try:
            conn = get_db()
            conn.execute('''
                INSERT INTO users (id_number, lastname, firstname, middlename, course, course_level, email, address, password)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            ''', (id_number, lastname, firstname, middlename, course, int(course_level), email, address, hash_password(password)))
            conn.commit()
            conn.close()
            return render_template('index.html', register_success=True, show_page='login')
        except sqlite3.IntegrityError as e:
            if 'id_number' in str(e):
                error = 'ID Number already registered.'
            elif 'email' in str(e):
                error = 'Email already registered.'
            else:
                error = 'Registration failed. Please try again.'

    return render_template('index.html', register_error=error, show_page='register')

# ─── STUDENT DASHBOARD ─────────────────────────────────────────────
@app.route('/student')
@login_required
def student_dashboard():
    return render_template('student_dashboard.html', user=session)

# ─── ADMIN DASHBOARD ───────────────────────────────────────────────
@app.route('/admin')
@admin_required
def admin_dashboard():
    conn = get_db()
    total_students  = conn.execute('SELECT COUNT(*) FROM users').fetchone()[0]
    currently_sitin = conn.execute("SELECT COUNT(*) FROM sitin WHERE status='Active'").fetchone()[0]
    total_sitin     = conn.execute('SELECT COUNT(*) FROM sitin').fetchone()[0]
    announcements   = conn.execute('SELECT * FROM announcements ORDER BY date DESC').fetchall()

    # Pie chart data - purpose counts
    purposes = conn.execute(
        "SELECT purpose, COUNT(*) as count FROM sitin GROUP BY purpose"
    ).fetchall()
    conn.close()

    return render_template('admin_dashboard.html',
        total_students=total_students,
        currently_sitin=currently_sitin,
        total_sitin=total_sitin,
        announcements=announcements,
        purposes=purposes
    )

# ─── ADMIN - STUDENTS ──────────────────────────────────────────────
@app.route('/admin/students')
@admin_required
def admin_students():
    conn = get_db()
    students = conn.execute('SELECT * FROM users ORDER BY lastname').fetchall()
    conn.close()
    return render_template('admin_students.html', students=students)

@app.route('/admin/students/delete/<id_number>')
@admin_required
def delete_student(id_number):
    conn = get_db()
    conn.execute('DELETE FROM users WHERE id_number = ?', (id_number,))
    conn.commit()
    conn.close()
    return redirect(url_for('admin_students'))

@app.route('/admin/students/edit/<id_number>', methods=['GET', 'POST'])
@admin_required
def edit_student(id_number):
    conn = get_db()
    if request.method == 'POST':
        lastname     = request.form.get('lastname')
        firstname    = request.form.get('firstname')
        middlename   = request.form.get('middlename')
        course       = request.form.get('course')
        course_level = request.form.get('course_level')
        email        = request.form.get('email')
        address      = request.form.get('address')
        conn.execute('''
            UPDATE users SET lastname=?, firstname=?, middlename=?, course=?, course_level=?, email=?, address=?
            WHERE id_number=?
        ''', (lastname, firstname, middlename, course, course_level, email, address, id_number))
        conn.commit()
        conn.close()
        return redirect(url_for('admin_students'))
    student = conn.execute('SELECT * FROM users WHERE id_number = ?', (id_number,)).fetchone()
    conn.close()
    return render_template('edit_student.html', student=student)

@app.route('/admin/students/reset_sessions')
@admin_required
def reset_sessions():
    conn = get_db()
    conn.execute('UPDATE users SET remaining_session = 30')
    conn.commit()
    conn.close()
    return redirect(url_for('admin_students'))

# ─── ADMIN - SEARCH ────────────────────────────────────────────────
@app.route('/admin/search', methods=['POST'])
@admin_required
def admin_search():
    query = request.form.get('query', '').strip()
    conn  = get_db()
    students = conn.execute('''
        SELECT * FROM users
        WHERE id_number LIKE ? OR firstname LIKE ? OR lastname LIKE ?
    ''', (f'%{query}%', f'%{query}%', f'%{query}%')).fetchall()
    conn.close()
    return render_template('admin_students.html', students=students, search=True, query=query)

# ─── ADMIN - SIT-IN ────────────────────────────────────────────────
@app.route('/admin/sitin')
@admin_required
def admin_sitin():
    conn     = get_db()
    sitins   = conn.execute('''
        SELECT s.*, u.firstname, u.lastname FROM sitin s
        JOIN users u ON s.id_number = u.id_number
        WHERE s.status = "Active"
        ORDER BY s.date DESC
    ''').fetchall()
    conn.close()
    return render_template('admin_sitin.html', sitins=sitins)

@app.route('/admin/sitin/add', methods=['POST'])
@admin_required
def add_sitin():
    id_number = request.form.get('id_number', '').strip()
    purpose   = request.form.get('purpose', '').strip()
    lab       = request.form.get('lab', '').strip()
    error     = None

    conn = get_db()
    user = conn.execute('SELECT * FROM users WHERE id_number = ?', (id_number,)).fetchone()

    if not user:
        error = 'Student not found.'
    elif user['remaining_session'] <= 0:
        error = 'Student has no remaining sessions.'
    else:
        conn.execute('''
            INSERT INTO sitin (id_number, purpose, lab, session)
            VALUES (?, ?, ?, ?)
        ''', (id_number, purpose, lab, user['remaining_session']))
        conn.execute('UPDATE users SET remaining_session = remaining_session - 1 WHERE id_number = ?', (id_number,))
        conn.commit()

    conn.close()
    return redirect(url_for('admin_sitin'))

@app.route('/admin/sitin/logout/<int:sitin_id>')
@admin_required
def sitin_logout(sitin_id):
    conn = get_db()
    conn.execute("UPDATE sitin SET status = 'Done' WHERE id = ?", (sitin_id,))
    conn.commit()
    conn.close()
    return redirect(url_for('admin_sitin'))

# ─── ADMIN - SIT-IN RECORDS ────────────────────────────────────────
@app.route('/admin/records')
@admin_required
def admin_records():
    conn   = get_db()
    sitins = conn.execute('''
        SELECT s.*, u.firstname, u.lastname FROM sitin s
        JOIN users u ON s.id_number = u.id_number
        ORDER BY s.date DESC
    ''').fetchall()
    conn.close()
    return render_template('admin_records.html', sitins=sitins)

# ─── ADMIN - ANNOUNCEMENTS ─────────────────────────────────────────
@app.route('/admin/announce', methods=['POST'])
@admin_required
def add_announcement():
    content = request.form.get('content', '').strip()
    if content:
        conn = get_db()
        conn.execute('INSERT INTO announcements (content) VALUES (?)', (content,))
        conn.commit()
        conn.close()
    return redirect(url_for('admin_dashboard'))

# ─── LOGOUT ────────────────────────────────────────────────────────
@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('home'))

# ─── GET STUDENT INFO (AJAX) ───────────────────────────────────────
@app.route('/admin/get_student/<id_number>')
@admin_required
def get_student(id_number):
    conn    = get_db()
    student = conn.execute('SELECT * FROM users WHERE id_number = ?', (id_number,)).fetchone()
    conn.close()
    if student:
        return jsonify({
            'found': True,
            'name': f"{student['firstname']} {student['middlename'] or ''} {student['lastname']}".strip(),
            'remaining_session': student['remaining_session']
        })
    return jsonify({'found': False})

# ─── RUN ───────────────────────────────────────────────────────────
def open_browser():
    import time
    time.sleep(1.5)
    webbrowser.open_new('http://127.0.0.1:5000')

if __name__ == '__main__':
    init_db()
    if os.environ.get('WERKZEUG_RUN_MAIN') == 'true':
        threading.Thread(target=open_browser).start()
    app.run(debug=True)
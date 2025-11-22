from flask import Flask, render_template, request, redirect, session, flash
import sqlite3
from werkzeug.security import generate_password_hash, check_password_hash
from functools import wraps

app = Flask(__name__)
app.secret_key = 'your-secret-key-here'

# --- Database Initialization ---
def init_db():
    conn = sqlite3.connect('database.db')
    cursor = conn.cursor()
    
    # Users table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS users  (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            password TEXT NOT NULL
        )
    ''')

    # Items table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS items (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            type TEXT NOT NULL,
            location TEXT NOT NULL,
            description TEXT NOT NULL,
            date TEXT NOT NULL,
            contact TEXT,
            returned INTEGER DEFAULT 0
        )
    ''')
    conn.commit()
    conn.close()

init_db()

# --- Login required decorator ---
def login_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session:
            flash('Please register or login first.', 'warning')
            return redirect('/login')
        return f(*args, **kwargs)
    return decorated_function

# --- Routes ---
@app.route('/')
@login_required
def index():
    conn = sqlite3.connect('database.db')
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM items")
    items = cursor.fetchall()
    conn.close()
    return render_template('index.html', items=items)

@app.route('/matches')
@login_required
def find_matches():
    conn = sqlite3.connect('database.db')
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM items WHERE type='lost'")
    lost_items = cursor.fetchall()
    cursor.execute("SELECT * FROM items WHERE type='found'")
    found_items = cursor.fetchall()
    conn.close()

    matches = []
    for lost in lost_items:
        for found in found_items:
            if (
                lost[1].strip().lower() == found[1].strip().lower() and
                lost[3].strip().lower() == found[3].strip().lower() and
                not lost[7] and not found[7]
            ):
                matches.append((lost, found))
    return render_template('matches.html', matches=matches)

# --- Add/Edit/Delete/Return routes (require login) ---
@app.route('/add', methods=['POST'])
@login_required
def add_item():
    name = request.form['itemName']
    type_ = request.form['itemType']
    location = request.form['itemLocation']
    description = request.form['itemDescription']
    date = request.form['itemDate']
    contact = request.form['itemContact']

    conn = sqlite3.connect('database.db')
    cursor = conn.cursor()
    cursor.execute('''
        INSERT INTO items (name, type, location, description, date, contact)
        VALUES (?, ?, ?, ?, ?, ?)
    ''', (name, type_, location, description, date, contact))
    conn.commit()
    conn.close()
    return redirect('/')

@app.route('/delete/<int:item_id>')
@login_required
def delete_item(item_id):
    conn = sqlite3.connect('database.db')
    cursor = conn.cursor()
    cursor.execute('DELETE FROM items WHERE id=?', (item_id,))
    conn.commit()
    conn.close()
    return redirect('/')

@app.route('/edit/<int:item_id>', methods=['POST'])
@login_required
def edit_item(item_id):
    new_desc = request.form['newDescription']
    conn = sqlite3.connect('database.db')
    cursor = conn.cursor()
    cursor.execute('UPDATE items SET description=? WHERE id=?', (new_desc, item_id))
    conn.commit()
    conn.close()
    return redirect('/')

@app.route('/return/<int:item_id>')
@login_required
def mark_returned(item_id):
    conn = sqlite3.connect('database.db')
    cursor = conn.cursor()
    cursor.execute('UPDATE items SET returned=1 WHERE id=?', (item_id,))
    conn.commit()
    conn.close()
    return redirect('/')

# --- Auth routes ---
@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        hashed_password = generate_password_hash(password)

        try:
            conn = sqlite3.connect('database.db')
            cursor = conn.cursor()
            cursor.execute("INSERT INTO users (username, password) VALUES (?, ?)", (username, hashed_password))
            conn.commit()
            conn.close()
            flash('Registration successful! Please log in.', 'success')
            return redirect('/login')
        except sqlite3.IntegrityError:
            flash('Username already exists. Try another.', 'danger')
            return redirect('/register')

    return render_template('register.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']

        conn = sqlite3.connect('database.db')
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM users WHERE username=?", (username,))
        user = cursor.fetchone()
        conn.close()

        if user and check_password_hash(user[2], password):
            session['user_id'] = user[0]
            session['username'] = user[1]
            flash(f'Welcome {username}!', 'success')
            return redirect('/')
        else:
            flash('Invalid credentials', 'danger')
            return redirect('/login')

    return render_template('login.html')

@app.route('/logout')
def logout():
    session.clear()
    flash('Logged out successfully.', 'success')
    return redirect('/login')


if __name__ == '__main__':
    app.run(debug=True)

from flask import Flask, render_template, request, redirect
import sqlite3

app = Flask(__name__)


def init_db():
    conn = sqlite3.connect('database.db')
    cursor = conn.cursor()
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


@app.route('/')
def index():
    conn = sqlite3.connect('database.db')
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM items")
    items = cursor.fetchall()
    conn.close()
    return render_template('index.html', items=items)


@app.route('/add', methods=['POST'])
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
def delete_item(item_id):
    conn = sqlite3.connect('database.db')
    cursor = conn.cursor()
    cursor.execute('DELETE FROM items WHERE id=?', (item_id,))
    conn.commit()
    conn.close()
    return redirect('/')


@app.route('/edit/<int:item_id>', methods=['POST'])
def edit_item(item_id):
    new_desc = request.form['newDescription']
    conn = sqlite3.connect('database.db')
    cursor = conn.cursor()
    cursor.execute('UPDATE items SET description=? WHERE id=?', (new_desc, item_id))
    conn.commit()
    conn.close()
    return redirect('/')


@app.route('/return/<int:item_id>')
def mark_returned(item_id):
    conn = sqlite3.connect('database.db')
    cursor = conn.cursor()
    cursor.execute('UPDATE items SET returned=1 WHERE id=?', (item_id,))
    conn.commit()
    conn.close()
    return redirect('/')


@app.route('/matches')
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

if __name__ == '__main__':
    app.run(debug=True)

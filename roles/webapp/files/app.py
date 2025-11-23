from flask import Flask, render_template, request, redirect, url_for
import psycopg2
import os
from datetime import datetime

app = Flask(__name__)

DB_HOST = os.getenv('DB_HOST', 'localhost')
DB_NAME = os.getenv('DB_NAME', 'webapp_db')
DB_USER = os.getenv('DB_USER', 'webapp_user')
DB_PASSWORD = os.getenv('DB_PASSWORD', 'password')

def get_db_connection():
    """Create database connection"""
    try:
        conn = psycopg2.connect(
            host=DB_HOST,
            database=DB_NAME,
            user=DB_USER,
            password=DB_PASSWORD
        )
        return conn
    except Exception as e:
        print(f"Database connection error: {e}")
        return None

def init_db():
    """Initialize database table"""
    conn = get_db_connection()
    if conn:
        try:
            cur = conn.cursor()
            cur.execute('''
                CREATE TABLE IF NOT EXISTS messages (
                    id SERIAL PRIMARY KEY,
                    content TEXT NOT NULL,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            ''')
            conn.commit()
            cur.close()
            conn.close()
            print("Database initialized successfully")
        except Exception as e:
            print(f"Database initialization error: {e}")

@app.route('/')
def index():
    """Display all messages"""
    conn = get_db_connection()
    messages = []
    db_status = "Connected"
    
    if conn:
        try:
            cur = conn.cursor()
            cur.execute('SELECT id, content, created_at FROM messages ORDER BY created_at DESC')
            messages = cur.fetchall()
            cur.close()
            conn.close()
        except Exception as e:
            db_status = f"Error: {e}"
    else:
        db_status = "Connection Failed"
    
    return render_template('index.html', messages=messages, db_status=db_status)

@app.route('/add', methods=['POST'])
def add_message():
    """Add a new message"""
    content = request.form.get('content')
    
    if content:
        conn = get_db_connection()
        if conn:
            try:
                cur = conn.cursor()
                cur.execute('INSERT INTO messages (content) VALUES (%s)', (content,))
                conn.commit()
                cur.close()
                conn.close()
            except Exception as e:
                print(f"Error adding message: {e}")
    
    return redirect(url_for('index'))

@app.route('/delete/<int:msg_id>')
def delete_message(msg_id):
    """Delete a message"""
    conn = get_db_connection()
    if conn:
        try:
            cur = conn.cursor()
            cur.execute('DELETE FROM messages WHERE id = %s', (msg_id,))
            conn.commit()
            cur.close()
            conn.close()
        except Exception as e:
            print(f"Error deleting message: {e}")
    
    return redirect(url_for('index'))

@app.route('/health')
def health():
    """Health check endpoint"""
    conn = get_db_connection()
    if conn:
        conn.close()
        return {"status": "healthy", "database": "connected"}, 200
    return {"status": "unhealthy", "database": "disconnected"}, 500

if __name__ == '__main__':
    init_db()
    app.run(host='0.0.0.0', port=5000, debug=False)

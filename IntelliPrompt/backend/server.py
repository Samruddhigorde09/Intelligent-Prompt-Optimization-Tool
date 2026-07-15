import sqlite3
from flask import Flask, request, jsonify
from flask_cors import CORS
import datetime

app = Flask(__name__)
CORS(app)

DB_FILE = "project_data.db"

def init_db():
    """Initializes the SQLite database and creates the prompt history table."""
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS prompt_history (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            original_prompt TEXT NOT NULL,
            optimized_prompt TEXT NOT NULL,
            persona TEXT,
            task TEXT,
            context TEXT,
            constraints TEXT,
            clarity_score INTEGER,
            timestamp DATETIME DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    conn.commit()
    conn.close()

@app.route('/api/history', methods=['POST'])
def save_prompt():
    data = request.json
    try:
        conn = sqlite3.connect(DB_FILE)
        cursor = conn.cursor()
        cursor.execute('''
            INSERT INTO prompt_history 
            (original_prompt, optimized_prompt, persona, task, context, constraints, clarity_score)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        ''', (
            data['original'], 
            data['optimized'], 
            data.get('persona'),
            data.get('task'),
            data.get('context'),
            data.get('constraints'),
            data.get('score')
        ))
        conn.commit()
        new_id = cursor.lastrowid
        conn.close()
        return jsonify({"status": "success", "id": new_id}), 201
    except Exception as e:
        return jsonify({"status": "error", "message": str(e)}), 500

@app.route('/api/history', methods=['GET'])
def get_history():
    try:
        conn = sqlite3.connect(DB_FILE)
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()
        cursor.execute('SELECT * FROM prompt_history ORDER BY timestamp DESC')
        rows = cursor.fetchall()
        history = [dict(row) for row in rows]
        conn.close()
        return jsonify(history), 200
    except Exception as e:
        return jsonify({"status": "error", "message": str(e)}), 500

@app.route('/api/history/<int:prompt_id>', methods=['DELETE'])
def delete_prompt(prompt_id):
    try:
        conn = sqlite3.connect(DB_FILE)
        cursor = conn.cursor()
        cursor.execute('DELETE FROM prompt_history WHERE id = ?', (prompt_id,))
        conn.commit()
        conn.close()
        return jsonify({"status": "success"}), 200
    except Exception as e:
        return jsonify({"status": "error", "message": str(e)}), 500

if __name__ == '__main__':
    init_db()
    print("SQLite Database Initialized. Server running on http://localhost:5000")
    app.run(port=5000, debug=True)
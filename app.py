from flask import Flask, request, jsonify
import sqlite3
from flask_cors import CORS

app = Flask(__name__)
CORS(app)

DB_NAME = "project.db"

# 🔹 Connect to DB
def get_db_connection():
    conn = sqlite3.connect(DB_NAME)
    conn.row_factory = sqlite3.Row
    return conn


# 🔐 LOGIN
@app.route('/login', methods=['POST'])
def login():
    data = request.json
    email = data['email']
    password = data['password']

    conn = get_db_connection()
    user = conn.execute(
        "SELECT * FROM user WHERE email = ?",
        (email,)
    ).fetchone()

    conn.close()

    if user:
        # NOTE: In real project → compare hashed password
        if password == user['master_password_hash']:
            return jsonify({"message": "Login successful", "user_id": user['user_id']})
    
    return jsonify({"message": "Invalid credentials"}), 401


# ➕ ADD CREDENTIAL
@app.route('/add', methods=['POST'])
def add_credential():
    data = request.json

    conn = get_db_connection()
    conn.execute("""
        INSERT INTO credential (user_id, site, username, password_hash)
        VALUES (?, ?, ?, ?)
    """, (data['user_id'], data['site'], data['username'], data['password']))
    
    conn.commit()
    conn.close()

    return jsonify({"message": "Credential added"})


# 📄 VIEW ALL
@app.route('/credentials/<int:user_id>', methods=['GET'])
def get_credentials(user_id):
    conn = get_db_connection()
    
    creds = conn.execute(
        "SELECT * FROM credential WHERE user_id = ?",
        (user_id,)
    ).fetchall()

    conn.close()

    return jsonify([dict(row) for row in creds])


# 🔍 SEARCH
@app.route('/search', methods=['GET'])
def search():
    user_id = request.args.get('user_id')
    site = request.args.get('site')

    conn = get_db_connection()

    results = conn.execute("""
        SELECT * FROM credential 
        WHERE user_id = ? AND site LIKE ?
    """, (user_id, f"%{site}%")).fetchall()

    conn.close()

    return jsonify([dict(row) for row in results])


# ❌ DELETE
@app.route('/delete/<int:credential_id>', methods=['DELETE'])
def delete_credential(credential_id):
    conn = get_db_connection()

    conn.execute(
        "DELETE FROM credential WHERE credential_id = ?",
        (credential_id,)
    )

    conn.commit()
    conn.close()

    return jsonify({"message": "Deleted successfully"})


# ▶️ RUN APP
if __name__ == '__main__':
    app.run(debug=True)
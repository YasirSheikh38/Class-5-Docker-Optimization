import os
from flask import Flask, request, redirect, url_for, render_template_string
from dotenv import load_dotenv
import mysql.connector
from mysql.connector import Error

load_dotenv()  # Load database settings from the .env file.

app = Flask(__name__)

def get_db_connection():
    return mysql.connector.connect(
        host=os.getenv("DB_HOST", "127.0.0.1"),
        port=int(os.getenv("DB_PORT", "3306")),
        user=os.getenv("DB_USER", "flaskuser"),
        password=os.getenv("DB_PASSWORD", ""),
        database=os.getenv("DB_NAME", "flaskdb"),
    )

def initialize_database():
    connection = get_db_connection()
    try:
        cursor = connection.cursor()
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS messages (
                id INT AUTO_INCREMENT PRIMARY KEY,
                message VARCHAR(255) NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)
        connection.commit()
        cursor.close()
    finally:
        connection.close()

PAGE = """
<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <title>Flask + MySQL on EC2</title>
  <style>
    body { font-family: Arial, sans-serif; max-width: 720px; margin: 50px auto; padding: 0 18px; }
    input { padding: 10px; width: 70%; }
    button { padding: 10px 14px; cursor: pointer; }
    li { margin: 12px 0; }
  </style>
</head>
<body>
  <h1>Flask + MySQL is running</h1>
  <p>Messages below are stored in MySQL.</p>
  <form method="post">
    <input name="message" maxlength="255" placeholder="Enter a message" required>
    <button type="submit">Save</button>
  </form>
  <h2>Saved messages</h2>
  <ul>
    {% for item in messages %}
      <li>{{ item[1] }} <small>({{ item[2] }})</small></li>
    {% else %}
      <li>No messages yet.</li>
    {% endfor %}
  </ul>
</body>
</html>
"""

@app.route("/", methods=["GET", "POST"])
def index():
    if request.method == "POST":
        message = request.form.get("message", "").strip()
        if message:
            connection = get_db_connection()
            try:
                cursor = connection.cursor()
                cursor.execute(
                    "INSERT INTO messages (message) VALUES (%s)",
                    (message,)
                )
                connection.commit()
                cursor.close()
            finally:
                connection.close()
        return redirect(url_for("index"))

    connection = get_db_connection()
    try:
        cursor = connection.cursor()
        cursor.execute(
            "SELECT id, message, created_at FROM messages ORDER BY id DESC"
        )
        messages = cursor.fetchall()
        cursor.close()
    finally:
        connection.close()

    return render_template_string(PAGE, messages=messages)

@app.route("/health")
def health():
    try:
        connection = get_db_connection()
        connection.close()
        return {"status": "ok", "database": "connected"}, 200
    except Error:
        app.logger.exception("Database health check failed")
        return {"status": "error", "database": "unavailable"}, 503

if __name__ == "__main__":
    # 0.0.0.0 makes the app reachable through the EC2 instance network interface.
    app.run(host="0.0.0.0", port=5000, debug=False)

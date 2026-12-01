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
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>FlaskFlow | Message Dashboard</title>

    <link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap" rel="stylesheet">

    <style>
        * {
            margin: 0;
            padding: 0;
            box-sizing: border-box;
        }

        body {
            font-family: 'Inter', sans-serif;
            background: #0b1020;
            color: #f8fafc;
            min-height: 100vh;
            padding: 40px 20px;
            background-image:
                radial-gradient(circle at 10% 10%, rgba(99,102,241,0.18), transparent 35%),
                radial-gradient(circle at 90% 80%, rgba(14,165,233,0.13), transparent 35%);
        }

        .container {
            max-width: 850px;
            margin: auto;
        }

        .navbar {
            display: flex;
            justify-content: space-between;
            align-items: center;
            margin-bottom: 55px;
        }

        .logo {
            font-size: 22px;
            font-weight: 800;
            letter-spacing: -1px;
        }

        .logo span {
            color: #818cf8;
        }

        .status {
            display: flex;
            align-items: center;
            gap: 8px;
            background: rgba(34,197,94,0.1);
            border: 1px solid rgba(34,197,94,0.25);
            color: #4ade80;
            padding: 9px 15px;
            border-radius: 30px;
            font-size: 12px;
            font-weight: 600;
        }

        .dot {
            width: 7px;
            height: 7px;
            background: #4ade80;
            border-radius: 50%;
            box-shadow: 0 0 10px #4ade80;
        }

        .hero {
            margin-bottom: 35px;
        }

        .tag {
            color: #a5b4fc;
            font-size: 12px;
            font-weight: 700;
            letter-spacing: 2px;
            text-transform: uppercase;
            margin-bottom: 15px;
        }

        h1 {
            font-size: clamp(32px, 6vw, 48px);
            font-weight: 800;
            letter-spacing: -2px;
            margin-bottom: 12px;
        }

        h1 span {
            background: linear-gradient(90deg, #818cf8, #38bdf8);
            -webkit-background-clip: text;
            background-clip: text;
            color: transparent;
        }

        .subtitle {
            color: #94a3b8;
            font-size: 15px;
            line-height: 1.7;
        }

        .card {
            background: rgba(30,41,59,0.65);
            border: 1px solid rgba(148,163,184,0.15);
            border-radius: 20px;
            padding: 28px;
            margin-bottom: 25px;
            backdrop-filter: blur(15px);
            box-shadow: 0 20px 50px rgba(0,0,0,0.2);
        }

        .card-header {
            display: flex;
            align-items: center;
            gap: 12px;
            margin-bottom: 22px;
        }

        .icon {
            width: 42px;
            height: 42px;
            display: flex;
            align-items: center;
            justify-content: center;
            background: rgba(129,140,248,0.15);
            border-radius: 12px;
            font-size: 20px;
        }

        h2 {
            font-size: 18px;
            font-weight: 700;
        }

        .card-header p {
            color: #94a3b8;
            font-size: 12px;
            margin-top: 5px;
        }

        .input-group {
            display: flex;
            gap: 12px;
        }

        input {
            flex: 1;
            min-width: 0;
            background: #0f172a;
            border: 1px solid #334155;
            border-radius: 12px;
            padding: 15px 17px;
            color: white;
            font-family: inherit;
            font-size: 14px;
            outline: none;
            transition: 0.3s;
        }

        input:focus {
            border-color: #818cf8;
            box-shadow: 0 0 0 3px rgba(129,140,248,0.12);
        }

        input::placeholder {
            color: #64748b;
        }

        button {
            border: none;
            border-radius: 12px;
            padding: 0 24px;
            background: linear-gradient(135deg, #6366f1, #0ea5e9);
            color: white;
            font-family: inherit;
            font-size: 14px;
            font-weight: 700;
            cursor: pointer;
            transition: 0.3s;
        }

        button:hover {
            transform: translateY(-2px);
            box-shadow: 0 8px 25px rgba(99,102,241,0.3);
        }

        .messages-header {
            display: flex;
            justify-content: space-between;
            align-items: center;
            margin-bottom: 22px;
        }

        .count {
            background: rgba(129,140,248,0.15);
            color: #a5b4fc;
            border-radius: 20px;
            padding: 6px 12px;
            font-size: 12px;
            font-weight: 700;
        }

        .message-list {
            display: flex;
            flex-direction: column;
            gap: 12px;
        }

        .message-item {
            display: flex;
            align-items: center;
            gap: 15px;
            padding: 17px;
            background: rgba(15,23,42,0.75);
            border: 1px solid rgba(148,163,184,0.1);
            border-radius: 13px;
            transition: 0.25s;
        }

        .message-item:hover {
            border-color: rgba(129,140,248,0.5);
            transform: translateX(4px);
        }

        .message-icon {
            width: 38px;
            height: 38px;
            flex-shrink: 0;
            background: rgba(56,189,248,0.12);
            color: #38bdf8;
            border-radius: 10px;
            display: flex;
            align-items: center;
            justify-content: center;
        }

        .message-content {
            flex: 1;
            min-width: 0;
        }

        .message-content p {
            font-size: 14px;
            line-height: 1.6;
            overflow-wrap: anywhere;
        }

        .message-content small {
            display: block;
            color: #64748b;
            font-size: 11px;
            margin-top: 5px;
        }

        .empty {
            text-align: center;
            padding: 45px 15px;
            color: #94a3b8;
        }

        .empty-icon {
            font-size: 35px;
            margin-bottom: 15px;
        }

        .empty h3 {
            color: #e2e8f0;
            margin-bottom: 8px;
            font-size: 16px;
        }

        .empty p {
            font-size: 13px;
        }

        footer {
            text-align: center;
            color: #64748b;
            font-size: 12px;
            margin-top: 40px;
        }

        footer span {
            color: #818cf8;
        }

        @media (max-width: 550px) {
            body {
                padding: 25px 15px;
            }

            .navbar {
                margin-bottom: 40px;
            }

            .card {
                padding: 20px;
            }

            .input-group {
                flex-direction: column;
            }

            button {
                padding: 15px;
            }

            h1 {
                letter-spacing: -1px;
            }
        }
    </style>
</head>

<body>

<div class="container">

    <nav class="navbar">
        <div class="logo">Flask<span>Flow.</span></div>

        <div class="status">
            <span class="dot"></span>
            System Online
        </div>
    </nav>

    <section class="hero">
        <div class="tag">Your Personal Dashboard</div>

        <h1>Manage your <span>Messages.</span></h1>

        <p class="subtitle">
            A simple and secure place to save your thoughts.
            Powered by Flask, Python and MySQL.
        </p>
    </section>

    <section class="card">

        <div class="card-header">
            <div class="icon">✍️</div>
            <div>
                <h2>Create a Message</h2>
                <p>Write something and save it to your database.</p>
            </div>
        </div>

        <form method="post">
            <div class="input-group">
                <input
                    type="text"
                    name="message"
                    maxlength="255"
                    placeholder="What's on your mind?"
                    required
                >
                <button type="submit">Save Message ↗</button>
            </div>
        </form>

    </section>

    <section class="card">

        <div class="messages-header">
            <div class="card-header" style="margin-bottom:0">
                <div class="icon">📩</div>
                <div>
                    <h2>Your Messages</h2>
                    <p>Stored safely in your MySQL database.</p>
                </div>
            </div>

            <span class="count">{{ messages|length }} Total</span>
        </div>

        <div class="message-list">

            {% for item in messages %}

                <div class="message-item">
                    <div class="message-icon">✉</div>

                    <div class="message-content">
                        <p>{{ item[1] }}</p>
                        <small>
                            Message #{{ item[0] }} · {{ item[2] }}
                        </small>
                    </div>
                </div>

            {% else %}

                <div class="empty">
                    <div class="empty-icon">📭</div>
                    <h3>No messages yet</h3>
                    <p>Your saved messages will appear here.</p>
                </div>

            {% endfor %}

        </div>

    </section>

    <footer>
        Built with <span>Flask</span> & <span>MySQL</span>
        · Hosted on AWS EC2
    </footer>

</div>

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

    # Create the table if it doesn't already exist
    initialize_database()

    # Start Flask application
    app.run(host="0.0.0.0", port=5000, debug=False)
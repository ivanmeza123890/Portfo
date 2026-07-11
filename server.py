from flask import Flask, render_template, url_for, request, redirect
import sqlite3
import os
from email_validator import EmailNotValidError, validate_email
from mailer import send_notification

app = Flask(__name__)

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_FILE = os.path.join(BASE_DIR, "database.db")

def init_db():
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS messages (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            email TEXT NOT NULL,
            subject TEXT NOT NULL,
            message TEXT NOT NULL
        )
    ''')
    conn.commit()
    conn.close()

init_db()

@app.route("/")
def hello_world():
    return render_template("index.html", success=False)

@app.route("/submit_form", methods=["POST", "GET"])
def submit_form():
	if request.method == "POST":
		try:
			email = (request.form.get("email") or "").strip()
			subject = (request.form.get("subject") or "").strip()
			message = (request.form.get("message") or "").strip()

			if not email or not message:
				return "Email and Message are required.", 400

			try:
				valid_email_data = validate_email(email, check_deliverability=True)
				email = valid_email_data.normalized
			except EmailNotValidError as e:
				return f"Invalid email address: {str(e)}", 400

			conn = sqlite3.connect(DB_FILE)
			cursor = conn.cursor()
			cursor.execute(
			    "INSERT INTO messages (email, subject, message) VALUES (?, ?, ?)",
			    (email, subject, message)
			)
			conn.commit()
			conn.close()

			send_notification(email, subject, message)

			return render_template("index.html", success=True)

		except Exception as e:
			print(f"!!! CRITICAL ERROR DETECTED: {e}")
			return "Something went wrong, try again.", 500

	return redirect(url_for("hello_world"))

if __name__ == "__main__":
    app.run(debug=True)

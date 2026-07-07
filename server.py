from flask import Flask, render_template, url_for, request, redirect
from pathlib import Path
import json
from email_validator import EmailNotValidError, validate_email
from mailer import send_notification

app = Flask(__name__)

db_file = Path("database.json")

if not db_file.exists() or db_file.stat().st_size == 0:
    with open(db_file, "w", encoding="utf-8") as file:
        json.dump([], file)

@app.route("/")
def hello_world():
    return render_template("index.html", success=False)

@app.route("/ivan/achilles")
def achilles():
    return "Achilles will live a long and happy life in the name of jesus!"

@app.route("/thankyou")
def thankyou():
	return render_template("thankyou.html")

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

			data = {
				"email": email,
				"subject": subject,
				"message": message
			}

			with open(db_file, "r+", encoding="utf-8") as file:
				file_data = json.load(file)
				file_data.append(data)
				file.seek(0)
				json.dump(file_data, file, indent=4)
				file.truncate()

			send_notification(email, subject, message)

			return render_template("index.html", success=True)

		except Exception as e:
			print(f"!!! CRITICAL ERROR DETECTED: {e}")
			return "Something went wrong, try again.", 500

	return redirect(url_for("hello_world"))

if __name__ == "__main__":
    app.run(debug=True)

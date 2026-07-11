import smtplib
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
import os
from dotenv import load_dotenv

load_dotenv()

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
dotenv_path = os.path.join(BASE_DIR, ".env")
load_dotenv(dotenv_path)

SENDER_EMAIL = os.environ.get("SENDER_EMAIL")
SENDER_PASSWORD = os.environ.get("SENDER_PASSWORD")
RECEIVER_EMAIL = os.environ.get("RECEIVER_EMAIL")

def send_notification(user_email, user_subject, user_message):
	try:
		msg = MIMEMultipart()
		msg["From"] = SENDER_EMAIL
		msg["To"] = RECEIVER_EMAIL
		msg["Subject"] = (f'\"{user_email}\" submited their message on your website: {user_subject}')
		body = f'{user_message}'
		msg.attach(MIMEText(body, "plain"))

		import socks
		import smtplib

		socks.set_default_proxy(socks.PROXY_TYPE_HTTP, "proxy.server", 3128)
		socks.wrapmodule(smtplib)

		server = smtplib.SMTP_SSL("smtp.gmail.com", 465)
		server.login(SENDER_EMAIL, SENDER_PASSWORD)
		server.send_message(msg)
		server.quit()

		print("--> Email alert sent successfully!")
		return True

	except Exception as e:
		print(f"--> Failed to send email alert: {e}")
		return False

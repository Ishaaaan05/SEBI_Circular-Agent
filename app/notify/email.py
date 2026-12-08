import os
import smtplib
from email.message import EmailMessage

from dotenv import load_dotenv

load_dotenv()


def send_email(subject, body):
    user = os.getenv("SMTP_USER")
    pwd = (os.getenv("SMTP_APP_PASSWORD") or "").replace(" ", "")
    to = os.getenv("ALERT_TO", user)
    if not user or not pwd:
        raise RuntimeError("SMTP_USER / SMTP_APP_PASSWORD missing in .env")
    msg = EmailMessage()
    msg["From"] = user
    msg["To"] = to
    msg["Subject"] = subject
    msg.set_content(body)
    with smtplib.SMTP_SSL("smtp.gmail.com", 465) as server:
        server.login(user, pwd)
        server.send_message(msg)
import os
import smtplib
from datetime import date
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from dotenv import load_dotenv

load_dotenv()

RECIPIENT = "krishnachaitanyareddykothakapu@gmail.com"


def send_digest(content: str, digest_date: date) -> bool:
    email = os.getenv("EMAIL")
    password = os.getenv("EMAIL_PASSWORD")

    if not email or not password:
        print("  EMAIL or EMAIL_PASSWORD not set in .env — skipping")
        return False

    subject = f"AI News Digest — {digest_date.strftime('%B %d, %Y')}"

    msg = MIMEMultipart("alternative")
    msg["Subject"] = subject
    msg["From"] = email
    msg["To"] = RECIPIENT

    msg.attach(MIMEText(content, "plain", "utf-8"))

    # Simple HTML version with light formatting
    html_body = "<html><body><pre style='font-family:Georgia,serif;max-width:680px;line-height:1.6'>"
    html_body += content.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
    html_body += "</pre></body></html>"
    msg.attach(MIMEText(html_body, "html", "utf-8"))

    try:
        with smtplib.SMTP("smtp.gmail.com", 587) as server:
            server.ehlo()
            server.starttls()
            server.login(email, password)
            server.sendmail(email, RECIPIENT, msg.as_string())
        return True
    except Exception as e:
        print(f"  Email failed: {e}")
        return False


if __name__ == "__main__":
    sent = send_digest("Test digest content.", date.today())
    print("Sent:", sent)

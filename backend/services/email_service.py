"""SMTP email sending service."""
import os
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from datetime import datetime
from dotenv import load_dotenv
from database.connection import get_supabase

load_dotenv()


def send_email(to_email: str, subject: str, body: str) -> bool:
    """Send an email via SMTP. Returns True on success."""
    smtp_host = os.getenv("SMTP_HOST", "smtp.gmail.com")
    smtp_port = int(os.getenv("SMTP_PORT", "587"))
    smtp_user = os.getenv("SMTP_USERNAME")
    smtp_pass = os.getenv("SMTP_PASSWORD")
    from_addr = os.getenv("EMAIL_FROM", smtp_user)

    if not smtp_user or not smtp_pass:
        raise RuntimeError("SMTP credentials not configured")

    msg = MIMEMultipart("alternative")
    msg["Subject"] = subject
    msg["From"] = from_addr
    msg["To"] = to_email

    # Plain text fallback + HTML version
    msg.attach(MIMEText(body, "plain"))
    html_body = body.replace("\n", "<br>")
    msg.attach(MIMEText(f"<html><body><p>{html_body}</p></body></html>", "html"))

    try:
        with smtplib.SMTP(smtp_host, smtp_port) as server:
            server.ehlo()
            server.starttls()
            server.login(smtp_user, smtp_pass)
            server.sendmail(from_addr, to_email, msg.as_string())
        return True
    except Exception as e:
        raise RuntimeError(f"Failed to send email: {e}")


def send_and_track(
    candidate_id: str,
    to_email: str,
    subject: str,
    body: str,
    email_type: str,
) -> dict:
    """Send email and record it in the database."""
    db = get_supabase()
    record = {
        "candidate_id": candidate_id,
        "recipient_email": to_email,
        "subject": subject,
        "content": body,
        "email_type": email_type,
        "status": "pending",
    }
    # Insert record first
    result = db.table("emails").insert(record).execute()
    email_id = result.data[0]["id"] if result.data else None

    try:
        send_email(to_email, subject, body)
        status = "sent"
        sent_at = datetime.utcnow().isoformat()
    except Exception as e:
        status = "failed"
        sent_at = None

    # Update status
    if email_id:
        update = {"status": status}
        if sent_at:
            update["sent_at"] = sent_at
        db.table("emails").update(update).eq("id", email_id).execute()

    return {"email_id": email_id, "status": status}

import logging
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from app.config import settings

logger = logging.getLogger(__name__)


def send_email(to: str, subject: str, body_html: str) -> bool:
    if not settings.SMTP_USER or not settings.SMTP_PASSWORD:
        logger.warning("Email not configured, skipping send to %s", to)
        return False
    try:
        msg = MIMEMultipart("alternative")
        msg["Subject"] = subject
        msg["From"] = settings.EMAIL_FROM
        msg["To"] = to
        msg.attach(MIMEText(body_html, "html"))
        with smtplib.SMTP(settings.SMTP_HOST, settings.SMTP_PORT) as server:
            server.starttls()
            server.login(settings.SMTP_USER, settings.SMTP_PASSWORD)
            server.send_message(msg)
        logger.info("Email sent to %s: %s", to, subject)
        return True
    except Exception as e:
        logger.error("Failed to send email to %s: %s", to, e)
        return False


def send_submission_confirmation(to_email: str, submitter_name: str, repo_name: str) -> None:
    body = f"""
    <h2>Assignment Submitted!</h2>
    <p>Hi {submitter_name},</p>
    <p>Your submission for <strong>{repo_name}</strong> has been received and is being analyzed.</p>
    <p>You'll receive your roast and highlights shortly. 🔥</p>
    """
    send_email(to_email, f"Submission Received: {repo_name}", body)


def send_feedback_ready(to_email: str, submitter_name: str, repo_name: str, score: int, submission_id: int) -> None:
    body = f"""
    <h2>Your Feedback is Ready! 🎯</h2>
    <p>Hi {submitter_name},</p>
    <p>The AI has finished analyzing <strong>{repo_name}</strong>.</p>
    <p>Your score: <strong>{score}/100</strong></p>
    <p>View your full roast and highlights in the dashboard.</p>
    """
    send_email(to_email, f"Feedback Ready: {repo_name} — Score: {score}/100", body)

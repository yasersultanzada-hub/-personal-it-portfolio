
import os
import smtplib
from email.message import EmailMessage

from flask import (
    Flask,
    render_template,
    request,
    redirect,
    url_for,
    flash
)
from dotenv import load_dotenv

load_dotenv()

app = Flask(__name__)

# Used for Flask flash messages
app.secret_key = os.getenv("FLASK_SECRET_KEY", "change-this-secret-key")


@app.route("/")
def home():
    return render_template("index.html")


@app.route("/contact", methods=["POST"])
def contact():

    name = request.form.get("name", "").strip()
    sender_email = request.form.get("email", "").strip()
    phone = request.form.get("phone", "").strip()
    subject = request.form.get("subject", "").strip()
    message = request.form.get("message", "").strip()

    # Validate required fields
    if not name or not sender_email or not subject or not message:
        flash("Please complete all required fields.", "error")
        return redirect(url_for("home") + "#contact")

    if "@" not in sender_email or "." not in sender_email.split("@")[-1]:
        flash("Please enter a valid email address.", "error")
        return redirect(url_for("home") + "#contact")

    # Load Gmail settings
    mail_username = os.getenv("MAIL_USERNAME")
    mail_password = os.getenv("MAIL_PASSWORD")

    if not mail_username or not mail_password:
        app.logger.error("Email configuration is missing.")
        flash("Email service is currently unavailable.", "error")
        return redirect(url_for("home") + "#contact")

    # Create email
    email = EmailMessage()

    email["Subject"] = f"Portfolio Contact: {subject}"
    email["From"] = mail_username
    email["To"] = mail_username
    email["Reply-To"] = sender_email

    email.set_content(
        f"New message from your portfolio website\n\n"
        f"Name: {name}\n"
        f"Email: {sender_email}\n"
        f"Phone: {phone or 'Not provided'}\n"
        f"Subject: {subject}\n\n"
        f"Message:\n{message}"
    )

    # Send email through Gmail
    try:
        with smtplib.SMTP_SSL("smtp.gmail.com", 465) as smtp:
            smtp.login(mail_username, mail_password)
            smtp.send_message(email)

        flash("Thank you! Your message has been sent successfully.", "success")

    except Exception:
        app.logger.exception("Email sending failed.")
        flash(
            "Sorry, your message could not be sent. Please try again later.",
            "error"
        )

    return redirect(url_for("home") + "#contact")


if __name__ == "__main__":
    app.run(debug=True)

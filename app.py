
import os
import smtplib
from email.message import EmailMessage

from flask import Flask, render_template, request
from dotenv import load_dotenv

# Load email settings from .env
load_dotenv()

# Create Flask application
app = Flask(__name__)


# Home page
@app.route("/")
def home():
    return render_template("index.html")


# Contact form
@app.route("/contact", methods=["POST"])
def contact():

    name = request.form.get("name", "").strip()
    sender_email = request.form.get("email", "").strip()
    phone = request.form.get("phone", "").strip()
    message = request.form.get("message", "").strip()

    # Check required fields
    if not name or not sender_email or not message:
        return "Please complete all required fields.", 400

    # Check email configuration
    mail_username = os.getenv("MAIL_USERNAME")
    mail_password = os.getenv("MAIL_PASSWORD")

    if not mail_username or not mail_password:
        return "Email configuration is missing.", 500

    # Create email
    email = EmailMessage()
    email["Subject"] = f"Portfolio Contact: {name}"
    email["From"] = mail_username
    email["To"] = mail_username
    email["Reply-To"] = sender_email

    email.set_content(
        f"Name: {name}\n"
        f"Email: {sender_email}\n"
        f"Phone: {phone or 'Not provided'}\n\n"
        f"Message:\n{message}"
    )

    # Send email
    try:
        with smtplib.SMTP_SSL("smtp.gmail.com", 465) as smtp:

            smtp.login(mail_username, mail_password)
            smtp.send_message(email)

        return """
        <h2>Thank you!</h2>
        <p>Your message was sent successfully.</p>
        <a href="/">Back to Home</a>
        """

    except Exception:
        app.logger.exception("Email sending failed")
        return "Sorry, we could not send your message. Please try again later.", 500


# Run application
if __name__ == "__main__":
    app.run(debug=True)

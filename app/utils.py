import random
import string
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from datetime import datetime, timedelta
import os

# Ces variables devraient idéalement être dans un fichier .env
SMTP_SERVER = os.getenv("SMTP_SERVER", "smtp.gmail.com")
SMTP_PORT = int(os.getenv("SMTP_PORT", "587"))
SMTP_USERNAME = os.getenv("SMTP_USERNAME", "votre-email@gmail.com")
SMTP_PASSWORD = os.getenv("SMTP_PASSWORD", "votre-mot-de-passe-app")
EMAIL_FROM = os.getenv("EMAIL_FROM", "noreply@api-property.com")

def generate_otp(length=6):
    """Génère un code OTP numérique de la longueur spécifiée."""
    return ''.join(random.choices(string.digits, k=length))

def send_otp_email(email_to: str, otp_code: str):
    """Envoie un email contenant le code OTP."""
    subject = "Votre code de vérification"
    body = f"Bonjour,\n\nVotre code de vérification est : {otp_code}\nCe code expirera dans 10 minutes.\n\nMerci !"

    message = MIMEMultipart()
    message["From"] = EMAIL_FROM
    message["To"] = email_to
    message["Subject"] = subject
    message.attach(MIMEText(body, "plain"))
    print(f"DEBUG: OTP pour {email_to} est {otp_code}")

    try:
        # Note: En production, utilisez un service comme SendGrid, Mailgun ou AWS SES
        # Pour le développement, ce bloc peut échouer si les identifiants ne sont pas configurés
        with smtplib.SMTP(SMTP_SERVER, SMTP_PORT) as server:
            server.starttls()
            server.login(SMTP_USERNAME, SMTP_PASSWORD)
            server.send_message(message)
        return True
    except Exception as e:
        print(f"Erreur lors de l'envoi de l'email : {e}")
        # En développement on affiche l'OTP dans la console si l'envoi échoue
        print(f"DEBUG: OTP pour {email_to} est {otp_code}")
        return False

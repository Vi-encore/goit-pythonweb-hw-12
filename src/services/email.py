"""Email delivery helpers for verification and password reset flows."""

from fastapi_mail import FastMail, MessageSchema, ConnectionConfig, MessageType

from src.config.config import config
from src.services.auth import create_email_token

email_config = ConnectionConfig(
    MAIL_USERNAME=config.MAIL_USERNAME,
    MAIL_PASSWORD=config.MAIL_PASSWORD,
    MAIL_FROM=config.MAIL_FROM,
    MAIL_PORT=config.MAIL_PORT,
    MAIL_SERVER=config.MAIL_SERVER,
    # for using MailTrap
    # MAIL_STARTTLS=True,
    # MAIL_SSL_TLS=False,
    # if using Gmail - uncomment down bellow and disable up values
    MAIL_STARTTLS=False,
    MAIL_SSL_TLS=True,
    USE_CREDENTIALS=True,
    VALIDATE_CERTS=True,
)


async def send_verification_email(email: str, host: str):
    """Send an email verification link to a newly registered user."""

    token = create_email_token({"sub": email})
    verification_link = f"{host}/api/auth/verify-email/{token}"

    message = MessageSchema(
        subject="Verify your email",
        recipients=[email],
        body=f"""
        <html>
            <body>
                <h2>Email Verification</h2>
                <p>Click the link below to verify your email:</p>
                <a href="{verification_link}">Verify Email</a>
                <p>If you did not register, please ignore this email.</p>
            </body>
        </html>
        """,
        subtype=MessageType.html,
    )

    fm = FastMail(email_config)
    await fm.send_message(message)


async def send_password_reset_email(email: str, host: str):
    """Send a password reset link to an existing user."""

    token = create_email_token({"sub": email})
    reset_link = f"{host}/api/auth/reset-password/{token}"

    message = MessageSchema(
        subject="Reset your password",
        recipients=[email],
        body=f"""
        <html>
            <body>
                <h2>Password Reset</h2>
                <p>Click the link below to reset your password:</p>
                <a href="{reset_link}">Reset Password</a>
                <p>If you did not request this, you can ignore this email.</p>
            </body>
        </html>
        """,
        subtype=MessageType.html,
    )

    fm = FastMail(email_config)
    await fm.send_message(message)

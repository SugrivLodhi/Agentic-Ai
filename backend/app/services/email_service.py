from __future__ import annotations

import smtplib
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from typing import Any

from app.core.config import settings
from app.core.logging import get_logger
from app.core.security import create_email_verification_token, create_password_reset_token

logger = get_logger(__name__)


class EmailService:
    """
    Handles transactional email delivery via SMTP.
    All send_* methods are fire-and-forget: they log errors but do not raise,
    so a failed email never breaks the primary request flow.
    """

    def __init__(self) -> None:
        self._from = settings.EMAIL_FROM
        self._host = settings.SMTP_HOST
        self._port = settings.SMTP_PORT
        self._user = settings.SMTP_USER
        self._password = settings.SMTP_PASSWORD
        self._app_url = settings.APP_URL

    # ── Low-level send ────────────────────────────────────────────────────────

    def _send(self, to: str, subject: str, html_body: str, text_body: str) -> None:
        msg = MIMEMultipart("alternative")
        msg["Subject"] = subject
        msg["From"] = self._from
        msg["To"] = to
        msg.attach(MIMEText(text_body, "plain"))
        msg.attach(MIMEText(html_body, "html"))

        try:
            with smtplib.SMTP(self._host, self._port, timeout=10) as server:
                server.ehlo()
                if self._port != 465:
                    server.starttls()
                if self._user and self._password:
                    server.login(self._user, self._password)
                server.sendmail(self._from, [to], msg.as_string())
            logger.info("email.sent", to=to, subject=subject)
        except Exception as exc:
            logger.error("email.send_failed", to=to, subject=subject, error=str(exc))

    # ── Template helpers ──────────────────────────────────────────────────────

    @staticmethod
    def _base_html(title: str, body_html: str) -> str:
        return f"""
<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>{title}</title>
  <style>
    body {{ font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif;
           background: #f4f4f5; margin: 0; padding: 0; }}
    .wrapper {{ max-width: 600px; margin: 40px auto; background: #fff;
                border-radius: 8px; overflow: hidden;
                box-shadow: 0 1px 3px rgba(0,0,0,.1); }}
    .header  {{ background: #6366f1; padding: 32px 40px; }}
    .header h1 {{ color: #fff; font-size: 22px; margin: 0; }}
    .body    {{ padding: 32px 40px; color: #374151; line-height: 1.6; }}
    .btn     {{ display: inline-block; margin: 24px 0; padding: 12px 28px;
                background: #6366f1; color: #fff; text-decoration: none;
                border-radius: 6px; font-weight: 600; font-size: 15px; }}
    .footer  {{ padding: 20px 40px; background: #f9fafb;
                font-size: 12px; color: #9ca3af; text-align: center; }}
  </style>
</head>
<body>
  <div class="wrapper">
    <div class="header"><h1>RecruitAI</h1></div>
    <div class="body">{body_html}</div>
    <div class="footer">
      &copy; 2026 RecruitAI &bull; You're receiving this because you signed up at RecruitAI.
    </div>
  </div>
</body>
</html>"""

    # ── Public send methods ───────────────────────────────────────────────────

    def send_welcome_email(self, to_email: str, full_name: str) -> None:
        """Sent after successful registration."""
        first = full_name.split()[0] if full_name else "there"
        verification_token = create_email_verification_token(to_email)
        verify_url = f"{self._app_url}/auth/verify-email?token={verification_token}"

        html = self._base_html(
            "Welcome to RecruitAI",
            f"""
            <p>Hi {first},</p>
            <p>Welcome to <strong>RecruitAI</strong>! Your account has been created.
               Please verify your email address to unlock all features.</p>
            <a class="btn" href="{verify_url}">Verify Email Address</a>
            <p>This link expires in 24 hours.</p>
            <p>If you didn't sign up, you can safely ignore this email.</p>
            """,
        )
        text = (
            f"Hi {first},\n\nWelcome to RecruitAI!\n\n"
            f"Verify your email: {verify_url}\n\n"
            "This link expires in 24 hours."
        )
        self._send(to_email, "Welcome to RecruitAI – Verify your email", html, text)

    def send_email_verification(self, to_email: str, full_name: str) -> None:
        """Re-send verification email."""
        self.send_welcome_email(to_email, full_name)

    def send_password_reset(self, to_email: str, full_name: str) -> None:
        """Send password reset link."""
        first = full_name.split()[0] if full_name else "there"
        reset_token = create_password_reset_token(to_email)
        reset_url = f"{self._app_url}/auth/reset-password?token={reset_token}"

        html = self._base_html(
            "Reset your RecruitAI password",
            f"""
            <p>Hi {first},</p>
            <p>We received a request to reset your password. Click the button below
               to set a new one.</p>
            <a class="btn" href="{reset_url}">Reset Password</a>
            <p>This link expires in <strong>2 hours</strong>.</p>
            <p>If you didn't request a password reset, please ignore this email —
               your password won't change.</p>
            """,
        )
        text = (
            f"Hi {first},\n\nReset your password here: {reset_url}\n\n"
            "This link expires in 2 hours."
        )
        self._send(to_email, "Reset your RecruitAI password", html, text)

    def send_team_invite(
        self,
        to_email: str,
        inviter_name: str,
        org_name: str,
        role: str,
        invite_token: str,
    ) -> None:
        """Invite a new team member to join an organisation."""
        invite_url = f"{self._app_url}/auth/accept-invite?token={invite_token}"

        html = self._base_html(
            f"You've been invited to {org_name}",
            f"""
            <p>Hi,</p>
            <p><strong>{inviter_name}</strong> has invited you to join
               <strong>{org_name}</strong> on RecruitAI as a
               <strong>{role}</strong>.</p>
            <a class="btn" href="{invite_url}">Accept Invitation</a>
            <p>This invitation expires in 7 days.</p>
            <p>If you don't have a RecruitAI account yet, you'll be prompted to
               create one after clicking the link above.</p>
            """,
        )
        text = (
            f"{inviter_name} has invited you to join {org_name} as {role}.\n\n"
            f"Accept here: {invite_url}"
        )
        self._send(
            to_email, f"You're invited to join {org_name} on RecruitAI", html, text
        )

    def send_resume_processed(
        self,
        to_email: str,
        recruiter_name: str,
        candidate_name: str,
        job_title: str,
        ai_score: float,
        candidate_url: str,
    ) -> None:
        """Notify recruiter that a resume has been processed and scored."""
        first = recruiter_name.split()[0] if recruiter_name else "there"
        score_color = (
            "#22c55e" if ai_score >= 70 else "#f59e0b" if ai_score >= 40 else "#ef4444"
        )

        html = self._base_html(
            "Resume processed",
            f"""
            <p>Hi {first},</p>
            <p>The resume for <strong>{candidate_name}</strong> applying to
               <strong>{job_title}</strong> has been processed by our AI.</p>
            <p>
              AI Match Score:&nbsp;
              <strong style="color:{score_color}; font-size:20px;">
                {ai_score:.0f}%
              </strong>
            </p>
            <a class="btn" href="{candidate_url}">View Candidate Profile</a>
            """,
        )
        text = (
            f"Resume for {candidate_name} ({job_title}) processed.\n"
            f"AI Score: {ai_score:.0f}%\nView profile: {candidate_url}"
        )
        self._send(
            to_email,
            f"Resume processed: {candidate_name} – {ai_score:.0f}% match",
            html,
            text,
        )

    def send_subscription_updated(
        self,
        to_email: str,
        full_name: str,
        org_name: str,
        new_plan: str,
    ) -> None:
        """Confirm a plan upgrade/downgrade."""
        first = full_name.split()[0] if full_name else "there"
        billing_url = f"{self._app_url}/dashboard/billing"

        html = self._base_html(
            "Subscription updated",
            f"""
            <p>Hi {first},</p>
            <p>Your <strong>{org_name}</strong> subscription has been updated to the
               <strong>{new_plan.capitalize()}</strong> plan.</p>
            <a class="btn" href="{billing_url}">View Billing Details</a>
            """,
        )
        text = (
            f"Hi {first},\n\n{org_name} is now on the {new_plan} plan.\n"
            f"View billing: {billing_url}"
        )
        self._send(
            to_email, f"Your RecruitAI plan has been updated to {new_plan}", html, text
        )


# Module-level singleton – import and use directly.
email_service = EmailService()

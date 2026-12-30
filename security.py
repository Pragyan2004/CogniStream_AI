"""Security headers, cookie settings and login throttling."""
import os
import time
from collections import defaultdict, deque
from datetime import timedelta

from flask import request
from werkzeug.middleware.proxy_fix import ProxyFix

# Inline scripts are still used by the templates, so 'unsafe-inline' stays for now.
CONTENT_SECURITY_POLICY = "; ".join([
    "default-src 'self'",
    "script-src 'self' 'unsafe-inline'",
    "style-src 'self' 'unsafe-inline' https://cdnjs.cloudflare.com https://fonts.googleapis.com",
    "font-src 'self' https://cdnjs.cloudflare.com https://fonts.gstatic.com",
    "img-src 'self' data: https://images.unsplash.com",
    "frame-src https://www.youtube.com",
    "connect-src 'self'",
    "object-src 'none'",
    "base-uri 'self'",
    "form-action 'self'",
    "frame-ancestors 'none'",
])

LOGIN_WINDOW = 15 * 60
MAX_FAILED_LOGINS = 5
failed_logins = defaultdict(deque)


def _recent_failures(email):
    attempts = failed_logins[(request.remote_addr, email)]
    now = time.monotonic()
    while attempts and now - attempts[0] > LOGIN_WINDOW:
        attempts.popleft()
    return attempts


def login_blocked(email):
    return len(_recent_failures(email)) >= MAX_FAILED_LOGINS


def record_failed_login(email):
    _recent_failures(email).append(time.monotonic())


def password_problem(password, username, email):
    if not 8 <= len(password) <= 128:
        return "The password must be 8 to 128 characters."
    if not any(c.isalpha() for c in password) or not any(c.isdigit() for c in password):
        return "The password needs at least one letter and one number."
    if password.lower() in {username.lower(), email.lower()}:
        return "The password must differ from your username and email."
    return None


def init_app(app):
    # Behind a host's proxy (Render, Heroku), use the visitor's address, not the proxy's.
    if os.getenv("TRUST_PROXY") == "1":
        app.wsgi_app = ProxyFix(app.wsgi_app, x_for=1, x_proto=1, x_host=1)
    secure = os.getenv("COOKIE_SECURE") == "1"  # set on any HTTPS deployment
    app.config.update(
        SESSION_COOKIE_HTTPONLY=True,
        SESSION_COOKIE_SAMESITE="Lax",
        SESSION_COOKIE_SECURE=secure,
        REMEMBER_COOKIE_HTTPONLY=True,
        REMEMBER_COOKIE_SAMESITE="Lax",
        REMEMBER_COOKIE_SECURE=secure,
        PERMANENT_SESSION_LIFETIME=timedelta(days=7),
    )

    @app.after_request
    def secure_headers(response):
        response.headers.setdefault("Content-Security-Policy", CONTENT_SECURITY_POLICY)
        response.headers.setdefault("X-Content-Type-Options", "nosniff")
        response.headers.setdefault("X-Frame-Options", "DENY")
        response.headers.setdefault("Referrer-Policy", "strict-origin-when-cross-origin")
        response.headers.setdefault("Permissions-Policy", "camera=(), microphone=(), geolocation=()")
        if request.is_secure:
            response.headers.setdefault("Strict-Transport-Security", "max-age=31536000")
        # Signed-in pages hold personal data, so shared computers must not cache them.
        if request.endpoint != "static" and "session" in request.cookies:
            response.headers.setdefault("Cache-Control", "no-store")
        return response

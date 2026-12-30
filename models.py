from datetime import datetime, timezone

from flask_login import UserMixin
from flask_sqlalchemy import SQLAlchemy

db = SQLAlchemy()


def utcnow():
    return datetime.now(timezone.utc).replace(tzinfo=None)


class User(UserMixin, db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password = db.Column(db.String(200), nullable=False)
    created_at = db.Column(db.DateTime, default=utcnow)
    saved_responses = db.relationship("SavedResponse", backref="user", lazy=True)


class SavedResponse(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("user.id"), nullable=False)
    topic = db.Column(db.String(200), nullable=False)
    response_type = db.Column(db.String(50), nullable=False)
    content = db.Column(db.Text, nullable=False)
    created_at = db.Column(db.DateTime, default=utcnow)


class ModuleCompletion(db.Model):
    __table_args__ = (db.UniqueConstraint("user_id", "course_id", "module_index"),)

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("user.id"), nullable=False)
    course_id = db.Column(db.String(50), nullable=False)
    module_index = db.Column(db.Integer, nullable=False)


class QuizAttempt(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("user.id"), nullable=False)
    course_id = db.Column(db.String(50), nullable=False)
    module_index = db.Column(db.Integer, nullable=False)  # 0 = whole course
    questions = db.Column(db.JSON, nullable=False)  # includes the answer key, never sent before submit
    answers = db.Column(db.JSON)
    score = db.Column(db.Integer)  # percent, empty until submitted
    created_at = db.Column(db.DateTime, default=utcnow)


class Assessment(db.Model):
    """Open questions answered in the learner's own words and graded by AI."""

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("user.id"), nullable=False)
    subject = db.Column(db.String(200), nullable=False)
    level = db.Column(db.String(20), nullable=False)
    questions = db.Column(db.JSON, nullable=False)  # includes model-answer points, hidden until graded
    answers = db.Column(db.JSON)
    report = db.Column(db.JSON)
    score = db.Column(db.Integer)  # percent
    created_at = db.Column(db.DateTime, default=utcnow)


class TutorMessage(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("user.id"), nullable=False)
    course_id = db.Column(db.String(50), nullable=False)
    role = db.Column(db.String(10), nullable=False)  # "user" or "assistant"
    content = db.Column(db.Text, nullable=False)  # Markdown


class Resume(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("user.id"), nullable=False)
    target_role = db.Column(db.String(120), nullable=False)
    content = db.Column(db.Text, nullable=False)  # Markdown
    score = db.Column(db.Integer, nullable=False)
    suggestions = db.Column(db.JSON, nullable=False)
    created_at = db.Column(db.DateTime, default=utcnow)


class ContactMessage(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(170), nullable=False)
    email = db.Column(db.String(120), nullable=False)
    subject = db.Column(db.String(80))
    message = db.Column(db.Text, nullable=False)
    created_at = db.Column(db.DateTime, default=utcnow)


class Subscriber(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    email = db.Column(db.String(120), unique=True, nullable=False)
    created_at = db.Column(db.DateTime, default=utcnow)


class LLMLog(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    trace_id = db.Column(db.String(32), index=True, nullable=False)
    user_id = db.Column(db.Integer, index=True)
    feature = db.Column(db.String(40), nullable=False)
    step = db.Column(db.String(40))
    model = db.Column(db.String(80))
    prompt = db.Column(db.Text)
    response = db.Column(db.Text)
    error = db.Column(db.Text)
    latency_ms = db.Column(db.Integer)
    input_tokens = db.Column(db.Integer)
    output_tokens = db.Column(db.Integer)
    created_at = db.Column(db.DateTime, default=utcnow)


class EvalResult(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    trace_id = db.Column(db.String(32), index=True, nullable=False)
    name = db.Column(db.String(40), nullable=False)
    score = db.Column(db.Float, nullable=False)  # 0 to 1
    comment = db.Column(db.Text)
    created_at = db.Column(db.DateTime, default=utcnow)

"""Helpers shared by the routes."""
import time
from collections import defaultdict, deque

import markdown
import nh3
from flask import request
from flask_login import current_user

from models import ModuleCompletion, db

# Per visitor, so that one person cannot use up the model quota.
AI_REQUESTS_PER_MINUTE = 10
recent_ai_requests = defaultdict(deque)
AI_REQUESTS_PER_DAY = 200
daily_ai_requests = defaultdict(int)


def rate_limited():
    """In-memory limit: it is per process and resets on restart."""
    key = current_user.get_id() if current_user.is_authenticated else request.remote_addr
    now = time.monotonic()
    calls = recent_ai_requests[key]
    while calls and now - calls[0] > 60:
        calls.popleft()
    if len(calls) >= AI_REQUESTS_PER_MINUTE:
        return True
    day = (key, int(time.time() // 86400))
    if daily_ai_requests[day] >= AI_REQUESTS_PER_DAY:
        return True
    daily_ai_requests[day] += 1
    calls.append(now)
    return False


def render_markdown(text):
    html = markdown.markdown(text, extensions=["fenced_code", "nl2br", "tables", "sane_lists"])
    # Model output is untrusted: strip scripts and event handlers.
    return nh3.clean(html)


def completed_modules(course_id):
    if not current_user.is_authenticated:
        return []
    rows = ModuleCompletion.query.filter_by(user_id=current_user.id, course_id=course_id)
    return sorted(row.module_index for row in rows)


def mark_module_complete(course_id, module_index):
    if module_index not in completed_modules(course_id):
        db.session.add(ModuleCompletion(user_id=current_user.id, course_id=course_id, module_index=module_index))
        db.session.commit()

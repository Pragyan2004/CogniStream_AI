import os
import re
import secrets
from urllib.parse import urlsplit

import nh3
from dotenv import load_dotenv
from flask import Flask, abort, flash, jsonify, redirect, render_template, request, session, url_for
from flask_compress import Compress
from flask_login import LoginManager, current_user, login_required, login_user, logout_user
from flask_wtf.csrf import CSRFError, CSRFProtect
from werkzeug.security import check_password_hash, generate_password_hash

import features
import security
from ai import evals, graphs, llm
from courses import COURSES_DATA
from models import ContactMessage, QuizAttempt, SavedResponse, Subscriber, TutorMessage, User, db
from services import completed_modules, mark_module_complete, rate_limited, render_markdown

load_dotenv()

app = Flask(__name__)

secret_key = os.getenv("SECRET_KEY")
if not secret_key:
    secret_key = secrets.token_hex(32)
    app.logger.warning("SECRET_KEY is not set: using a temporary one, so logins end on restart.")
app.config["SECRET_KEY"] = secret_key
app.config["SQLALCHEMY_DATABASE_URI"] = os.getenv("DATABASE_URL", "sqlite:///learning.db")
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

MAX_TOPIC_LENGTH = 200
app.config["MAX_CONTENT_LENGTH"] = 2 * 1024 * 1024  # resume uploads

security.init_app(app)
Compress(app)
app.config["SEND_FILE_MAX_AGE_DEFAULT"] = 31536000  # asset URLs carry a version, see below
db.init_app(app)
csrf = CSRFProtect(app)
login_manager = LoginManager(app)
login_manager.login_view = "login"
login_manager.login_message_category = "error"


@login_manager.user_loader
def load_user(user_id):
    return db.session.get(User, int(user_id))


# Routes
@app.route("/")
def index():
    return render_template("index.html")


@app.route("/courses")
@login_required
def courses():
    available_courses = [{"id": k, **v} for k, v in COURSES_DATA.items()]
    return render_template("courses.html", courses=available_courses)


@app.route("/course/<course_id>")
@login_required
def course_detail(course_id):
    course = COURSES_DATA.get(course_id)
    if not course:
        flash("Course not found.", "error")
        return redirect(url_for("courses"))
    history = (TutorMessage.query.filter_by(user_id=current_user.id, course_id=course_id)
               .order_by(TutorMessage.id).all())
    chat = [(m.role, render_markdown(m.content) if m.role == "assistant" else m.content) for m in history]
    best = {}
    for attempt in QuizAttempt.query.filter_by(user_id=current_user.id, course_id=course_id):
        if attempt.score is not None:
            best[attempt.module_index] = max(attempt.score, best.get(attempt.module_index, 0))
    return render_template("course_detail.html", course=course, course_id=course_id,
                           completed=completed_modules(course_id), chat=chat, best=best)


@app.route("/course/<course_id>/module/<int:module_index>/complete", methods=["POST"])
@login_required
def complete_module(course_id, module_index):
    course = COURSES_DATA.get(course_id)
    if not course or not 1 <= module_index <= len(course["modules"]):
        abort(404)
    mark_module_complete(course_id, module_index)
    return jsonify({"success": True})


@app.route("/learn", methods=["GET", "POST"])
@login_required
def learn():
    if request.method == "GET":
        return render_template("learn.html", topic=request.args.get("topic", "")[:MAX_TOPIC_LENGTH])

    topic = request.form.get("topic", "").strip()
    if not topic or len(topic) > MAX_TOPIC_LENGTH:
        flash(f"Please enter a topic of up to {MAX_TOPIC_LENGTH} characters.", "error")
        return redirect(url_for("learn"))
    if rate_limited():
        flash("Too many requests. Please wait a minute and try again.", "error")
        return render_template("learn.html", topic=topic), 429

    user_id = current_user.id
    try:
        with llm.traced("study-pack", user_id) as (trace_id, config):
            sections = graphs.study_pack(topic, config)
    except llm.AIError as error:
        flash(str(error), "error")
        return render_template("learn.html", topic=topic), 502

    responses = {role: render_markdown(text or "This section could not be written just now. Please try again.")
                 for role, text in sections.items()}
    sections = {role: text for role, text in sections.items() if text}
    for role in sections:
        db.session.add(SavedResponse(user_id=user_id, topic=topic, response_type=role, content=responses[role]))
    db.session.commit()
    combined = "\n\n".join(f"{role}: {text[:2500]}" for role, text in sections.items())
    evals.score_later(app, trace_id, f"Teach me about {topic}", combined)

    return render_template("learn.html", topic=topic, responses=responses)


def safe_next_url():
    """Only follow ?next= when it points back into this site."""
    target = request.args.get("next", "")
    parts = urlsplit(target.replace("\\", "/"))
    if target.startswith("/") and not parts.scheme and not parts.netloc:
        return target
    return url_for("profile")


@app.route("/register", methods=["GET", "POST"])
def register():
    if current_user.is_authenticated:
        return redirect(url_for("profile"))
    if request.method == "POST":
        username = request.form.get("username", "").strip()
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")

        problem = security.password_problem(password, username, email)
        if rate_limited():
            flash("Too many requests. Please wait a minute and try again.", "error")
        elif not 3 <= len(username) <= 80 or not valid_email(email):
            flash("Enter a username of 3 to 80 characters and a valid email address.", "error")
        elif problem:
            flash(problem, "error")
        elif User.query.filter((User.username == username) | (User.email == email)).first():
            flash("That username or email is already registered.", "error")
        else:
            user = User(username=username, email=email, password=generate_password_hash(password))
            db.session.add(user)
            db.session.commit()
            session.clear()
            login_user(user)
            flash("Welcome to CogniStream AI!", "success")
            return redirect(safe_next_url())
    return render_template("register.html")


@app.route("/login", methods=["GET", "POST"])
def login():
    if current_user.is_authenticated:
        return redirect(url_for("profile"))
    if request.method == "POST":
        email = request.form.get("email", "").strip().lower()
        if security.login_blocked(email):
            flash("Too many failed attempts. Please wait 15 minutes and try again.", "error")
            return render_template("login.html"), 429
        user = User.query.filter_by(email=email).first()
        if user and check_password_hash(user.password, request.form.get("password", "")):
            session.clear()
            login_user(user)
            return redirect(safe_next_url())
        security.record_failed_login(email)
        flash("Wrong email or password.", "error")
    return render_template("login.html")


@app.route("/logout", methods=["POST"])
@login_required
def logout():
    logout_user()
    session.clear()
    return redirect(url_for("index"))


# A link is shown only when its address is set.
SOCIAL_LINKS = {
    "github": os.getenv("GITHUB_URL", "https://github.com/Pragyan2004/CogniStream_AI"),
    "twitter": os.getenv("TWITTER_URL"),
    "discord": os.getenv("DISCORD_URL"),
    "linkedin": os.getenv("LINKEDIN_URL"),
}


@app.context_processor
def inject_social_links():
    return dict(social_links=SOCIAL_LINKS)


@app.route("/resources")
@login_required
def resources():
    resources_list = [
        {"title": "FreeCodeCamp", "type": "Platform", "url": "https://freecodecamp.org", "desc": "Thousands of hours of free coding tutorials and certifications."},
        {"title": "Coursera", "type": "Platform", "url": "https://coursera.org", "desc": "Online courses from top universities and industry leaders."},
        {"title": "MDN Web Docs", "type": "Documentation", "url": "https://developer.mozilla.org", "desc": "The definitive resource for web platform technologies."},
        {"title": "PyTorch Tutorials", "type": "Documentation", "url": "https://pytorch.org/tutorials/", "desc": "Official tutorials for mastering deep learning with PyTorch."},
        {"title": "Salesforce Trailhead", "type": "Platform", "url": "https://trailhead.salesforce.com", "desc": "Free guided Salesforce training with hands-on practice orgs."},
        {"title": "SAP Learning", "type": "Platform", "url": "https://learning.sap.com", "desc": "SAP's own free learning journeys."},
        {"title": "AWS Skill Builder", "type": "Platform", "url": "https://skillbuilder.aws", "desc": "Free cloud courses from AWS."},
        {"title": "Microsoft Learn", "type": "Documentation", "url": "https://learn.microsoft.com/en-us/training/", "desc": "Free paths for Azure, Power BI and more."},
        {"title": "Google Skillshop", "type": "Platform", "url": "https://skillshop.withgoogle.com", "desc": "Free training for Google Ads, Analytics and more."},
        {"title": "OpenStax", "type": "Documentation", "url": "https://openstax.org/subjects/business", "desc": "Free peer-reviewed business and finance textbooks."},
    ]
    community_video = {"video_id": "aircAruvnKk", "title": "Inside our AI Community"}
    return render_template("resources.html", resources=resources_list, community_video=community_video)


@app.route("/profile")
@login_required
def profile():
    query = SavedResponse.query.filter_by(user_id=current_user.id)
    page = query.order_by(SavedResponse.created_at.desc(), SavedResponse.id.desc()).paginate(
        page=request.args.get("page", 1, type=int), per_page=8, error_out=False
    )
    progress = []
    for course_id, course in COURSES_DATA.items():
        done = len(completed_modules(course_id))
        if done:
            percent = round(100 * done / len(course["modules"]))
            progress.append({"id": course_id, "title": course["title"], "percent": percent, "done": done})
    quizzes = (QuizAttempt.query.filter(QuizAttempt.user_id == current_user.id, QuizAttempt.score.isnot(None))
               .order_by(QuizAttempt.id.desc()).limit(5).all())
    return render_template(
        "profile.html",
        quizzes=quizzes,
        course_titles={course_id: course["title"] for course_id, course in COURSES_DATA.items()},
        page=page,
        progress=progress,
        modules_done=sum(item["done"] for item in progress),
        topic_count=query.with_entities(SavedResponse.topic).distinct().count(),
    )


def own_response_or_404(response_id):
    return SavedResponse.query.filter_by(id=response_id, user_id=current_user.id).first_or_404()


@app.route("/get_response/<int:response_id>")
@login_required
def get_response(response_id):
    saved = own_response_or_404(response_id)
    # Cleaned again for rows saved before sanitising was added.
    return jsonify({"success": True, "topic": saved.topic, "content": nh3.clean(saved.content)})


@app.route("/delete_response/<int:response_id>", methods=["DELETE"])
@login_required
def delete_response(response_id):
    db.session.delete(own_response_or_404(response_id))
    db.session.commit()
    return jsonify({"success": True})


@app.route("/about")
def about():
    return render_template("about.html")

def valid_email(email):
    return len(email) <= 120 and re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", email) is not None


@app.route("/contact", methods=["GET", "POST"])
def contact():
    if request.method == "GET":
        return render_template("contact.html")
    form = {key: request.form.get(key, "").strip() for key in
            ("first_name", "last_name", "email", "subject", "message")}
    if not form["first_name"] or not valid_email(form["email"]) or not 1 <= len(form["message"]) <= 2000:
        flash("Enter your name, a valid email and a message of up to 2000 characters.", "error")
        return render_template("contact.html"), 400
    if rate_limited():
        flash("Too many requests. Please wait a minute and try again.", "error")
        return render_template("contact.html"), 429
    db.session.add(ContactMessage(
        name=f"{form['first_name']} {form['last_name']}"[:170], email=form["email"],
        subject=form["subject"][:80], message=form["message"],
    ))
    db.session.commit()
    flash("Thanks, your message was received.", "success")
    return redirect(url_for("contact"))


@app.route("/subscribe", methods=["POST"])
def subscribe():
    email = request.form.get("email", "").strip().lower()
    if not valid_email(email) or rate_limited():
        flash("Please enter a valid email address and try again.", "error")
    else:
        if not Subscriber.query.filter_by(email=email).first():
            db.session.add(Subscriber(email=email))
            db.session.commit()
        flash("You are subscribed.", "success")
    return redirect(url_for("index"))


@app.route("/privacy")
def privacy():
    return render_template("privacy.html")

@app.route("/terms")
def terms():
    return render_template("terms.html")

@app.route("/faq")
def faq():
    return render_template("faq.html")

@app.url_defaults
def version_static_files(endpoint, values):
    """Changed files get a new URL, so browsers can cache them for a long time."""
    if endpoint == "static" and "filename" in values:
        path = os.path.join(app.static_folder, values["filename"])
        if os.path.exists(path):
            values["v"] = int(os.path.getmtime(path))


features.register(app)

ERRORS = {
    404: ("Page not found", "That page does not exist, or it belongs to someone else."),
    413: ("File too large", "Uploads can be up to 2 MB. Please choose a smaller PDF."),
    500: ("Something went wrong", "The problem is on our side. Please try again."),
}


def error_page(code, title, message):
    if request.path.startswith("/api/") or request.is_json:
        return jsonify({"error": message}), code
    return render_template("error.html", title=title, message=message), code


for status in ERRORS:
    app.register_error_handler(status, lambda error, code=status: error_page(code, *ERRORS[code]))


@app.errorhandler(CSRFError)
def expired_form(error):
    return error_page(400, "This page has expired", "Go back, reload the page and send it again.")

# Create database tables
with app.app_context():
    db.create_all()

if __name__ == "__main__":
    app.run(debug=os.getenv("FLASK_DEBUG") == "1", port=int(os.getenv("PORT", "5000")))

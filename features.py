"""Quizzes, tutor chat, resume builder and the AI log page."""
import io
import os
import re

from flask import Response, abort, flash, jsonify, redirect, render_template, request, url_for
from flask_login import current_user, login_required
from pypdf import PdfReader
from sqlalchemy import func

from ai import evals, graphs, llm
from courses import COURSES_DATA
from models import Assessment, ContactMessage, EvalResult, LLMLog, QuizAttempt, Resume, Subscriber, TutorMessage, db
from services import mark_module_complete, rate_limited, render_markdown

PASS_MARK = 60
LEVELS = ["Beginner", "Intermediate", "Advanced"]
MAX_ANSWER_LENGTH = 1500
MAX_QUESTION_LENGTH = 1000
HISTORY_LIMIT = 8
RESUME_FIELDS = {
    "skills": "Skills",
    "experience": "Experience",
    "projects": "Projects",
    "education": "Education",
    "certifications": "Certifications and achievements",
}


def course_or_404(course_id):
    course = COURSES_DATA.get(course_id)
    if not course:
        abort(404)
    return course


def own_or_404(model, row_id):
    return model.query.filter_by(id=row_id, user_id=current_user.id).first_or_404()


def redact_contacts(text):
    """Keep email addresses and phone numbers out of model prompts and logs."""
    text = re.sub(r"[\w.+-]+@[\w-]+\.[\w.-]+", "[email]", text)
    return re.sub(r"\+?\d[\d\s()-]{8,}\d", "[phone]", text)


def read_pdf(upload):
    try:
        reader = PdfReader(io.BytesIO(upload.read()))
        return "\n".join(page.extract_text() or "" for page in reader.pages[:5])[:8000]
    except Exception:
        return ""


def is_admin():
    admins = {e.strip().lower() for e in os.getenv("ADMIN_EMAILS", "").split(",") if e.strip()}
    return current_user.email.lower() in admins


def register(app):
    # ---------- Quizzes ----------

    @app.route("/course/<course_id>/quiz/<int:module_index>", methods=["POST"])
    @login_required
    def start_quiz(course_id, module_index):
        course = course_or_404(course_id)
        if module_index > len(course["modules"]):
            abort(404)
        back = url_for("course_detail", course_id=course_id)
        if rate_limited():
            flash("Too many requests. Please wait a minute and try again.", "error")
            return redirect(back)

        if module_index:
            subject = f"the module '{course['modules'][module_index - 1]['title']}' of a {course['title']} course"
        else:
            titles = ", ".join(m["title"] for m in course["modules"])
            subject = f"a whole {course['title']} course covering {titles}"
        try:
            with llm.traced("quiz", current_user.id) as (trace_id, config):
                questions = graphs.quiz(subject, config)
        except llm.AIError as error:
            flash(str(error), "error")
            return redirect(back)

        attempt = QuizAttempt(user_id=current_user.id, course_id=course_id, module_index=module_index,
                              questions=questions)
        db.session.add(attempt)
        db.session.commit()
        evals.score_later(app, trace_id, f"Write a correct multiple-choice quiz on {subject}", str(questions))
        return redirect(url_for("quiz", attempt_id=attempt.id))

    @app.route("/quiz/<int:attempt_id>", methods=["GET", "POST"])
    @login_required
    def quiz(attempt_id):
        attempt = own_or_404(QuizAttempt, attempt_id)
        course = course_or_404(attempt.course_id)
        if request.method == "POST" and attempt.score is None:
            answers = [request.form.get(f"q{i}", -1, type=int) for i in range(len(attempt.questions))]
            right = sum(a == q["answer"] for a, q in zip(answers, attempt.questions))
            attempt.answers = answers
            attempt.score = round(100 * right / len(attempt.questions))
            db.session.commit()
            if attempt.module_index and attempt.score >= PASS_MARK:
                mark_module_complete(attempt.course_id, attempt.module_index)
            return redirect(url_for("quiz", attempt_id=attempt.id))

        title = (course["modules"][attempt.module_index - 1]["title"]
                 if attempt.module_index else "Final test")
        return render_template("quiz.html", attempt=attempt, course=course, title=title, pass_mark=PASS_MARK)

    # ---------- AI skill check ----------

    @app.route("/skill-check", methods=["GET", "POST"])
    @login_required
    def skill_check():
        past = Assessment.query.filter_by(user_id=current_user.id).order_by(Assessment.id.desc()).limit(10).all()

        def show(status=200):
            return render_template(
                "skill_check.html", past=past, levels=LEVELS,
                courses=[c["title"] for c in COURSES_DATA.values()],
                subject=request.values.get("subject", "")[:200],
            ), status

        if request.method == "GET":
            return show()
        subject = request.form.get("subject", "").strip()
        level = request.form.get("level")
        if not subject or len(subject) > 200 or level not in LEVELS:
            flash("Enter a subject of up to 200 characters and pick a level.", "error")
            return show(400)
        if rate_limited():
            flash("Too many requests. Please wait a minute and try again.", "error")
            return show(429)
        try:
            with llm.traced("skill-questions", current_user.id) as (_, config):
                questions = graphs.skill_questions(subject, level, config)
        except llm.AIError as error:
            flash(str(error), "error")
            return show(502)
        row = Assessment(user_id=current_user.id, subject=subject, level=level, questions=questions)
        db.session.add(row)
        db.session.commit()
        return redirect(url_for("scorecard", assessment_id=row.id))

    @app.route("/skill-check/<int:assessment_id>", methods=["GET", "POST"])
    @login_required
    def scorecard(assessment_id):
        row = own_or_404(Assessment, assessment_id)
        typed = row.answers

        def show(status=200):
            return render_template("scorecard.html", item=row, typed=typed, max_length=MAX_ANSWER_LENGTH), status

        if request.method == "GET" or row.score is not None:
            return show()
        typed = [request.form.get(f"a{i}", "").strip()[:MAX_ANSWER_LENGTH] for i in range(len(row.questions))]
        if not any(typed):
            flash("Answer at least one question.", "error")
            return show(400)
        if rate_limited():
            flash("Too many requests. Please wait a minute and try again.", "error")
            return show(429)
        items = [{**q, "answer": a} for q, a in zip(row.questions, typed)]
        try:
            with llm.traced("skill-grade", current_user.id) as (trace_id, config):
                report = graphs.grade(row.subject, items, config)
        except llm.AIError as error:
            flash(str(error), "error")
            return show(502)  # the typed answers stay in the form
        row.answers = typed
        row.report = report
        row.score = sum(m["score"] for m in report["marks"]) * 10 // len(report["marks"])
        db.session.commit()
        evals.score_later(app, trace_id, f"Grade these answers fairly: {items}", str(report))
        return redirect(url_for("scorecard", assessment_id=row.id))

    # ---------- Tutor chat ----------

    @app.route("/api/tutor", methods=["POST"])
    @login_required
    def tutor():
        data = request.get_json(silent=True)
        data = data if isinstance(data, dict) else {}
        question = data.get("question")
        if not isinstance(question, str) or not question.strip() or len(question) > MAX_QUESTION_LENGTH:
            return jsonify({"error": f"Please ask a question of up to {MAX_QUESTION_LENGTH} characters."}), 400
        course_id = data.get("course_id")
        course = COURSES_DATA.get(course_id) if isinstance(course_id, str) else None
        if not course:
            return jsonify({"error": "Unknown course."}), 400
        if rate_limited():
            return jsonify({"error": "Too many requests. Please wait a minute and try again."}), 429

        question = question.strip()
        recent = (TutorMessage.query.filter_by(user_id=current_user.id, course_id=course_id)
                  .order_by(TutorMessage.id.desc()).limit(HISTORY_LIMIT).all())
        history = [(m.role, m.content) for m in reversed(recent)]
        try:
            with llm.traced("tutor", current_user.id) as (trace_id, config):
                reply = graphs.tutor(course["title"], history, question, config)
        except llm.AIError as error:
            return jsonify({"error": str(error)}), 502

        for role, content in (("user", question), ("assistant", reply)):
            db.session.add(TutorMessage(user_id=current_user.id, course_id=course_id, role=role, content=content))
        db.session.commit()
        context = "\n".join(f"{role}: {text[:500]}" for role, text in history)
        evals.score_later(app, trace_id, f"{context}\nuser: {question}", reply)
        return jsonify({"html": render_markdown(reply)})

    @app.route("/api/tutor/<course_id>", methods=["DELETE"])
    @login_required
    def clear_tutor(course_id):
        TutorMessage.query.filter_by(user_id=current_user.id, course_id=course_id).delete()
        db.session.commit()
        return jsonify({"success": True})

    # ---------- Resume builder ----------

    @app.route("/resume", methods=["GET", "POST"])
    @login_required
    def resume_builder():
        resumes = Resume.query.filter_by(user_id=current_user.id).order_by(Resume.id.desc()).all()

        def show(status=200):
            return render_template("resume_form.html", resumes=resumes, fields=RESUME_FIELDS), status

        if request.method == "GET":
            return show()

        form = {key: request.form.get(key, "").strip() for key in
                ["full_name", "email", "phone", "links", "target_role", "job_description", *RESUME_FIELDS]}
        details = [f"{label}:\n{form[key][:4000]}" for key, label in RESUME_FIELDS.items() if form[key]]
        upload = request.files.get("old_resume")
        if upload and upload.filename:
            text = read_pdf(upload)
            if not text.strip():
                flash("Could not read text from that PDF.", "error")
                return show(400)
            details.append(f"Existing resume:\n{text}")

        if not form["full_name"] or not form["target_role"] or not details:
            flash("Enter your name, a target role, and some details or an existing resume.", "error")
            return show(400)
        if rate_limited():
            flash("Too many requests. Please wait a minute and try again.", "error")
            return show(429)

        role = form["target_role"][:120]
        job = redact_contacts(form["job_description"][:4000])
        facts = redact_contacts("\n\n".join(details))
        try:
            with llm.traced("resume", current_user.id) as (trace_id, config):
                result = graphs.resume(role, job, facts, config)
        except llm.AIError as error:
            flash(str(error), "error")
            return show(502)

        # The header is added here, so contact details never reach the model.
        contact = " | ".join(v[:200] for v in (form["email"], form["phone"], form["links"]) if v)
        content = f"# {form['full_name'][:100]}\n\n{contact}\n\n{result['draft']}"
        row = Resume(user_id=current_user.id, target_role=role, content=content,
                     score=result["score"], suggestions=result["suggestions"])
        db.session.add(row)
        db.session.commit()
        evals.score_later(app, trace_id, f"Resume for {role} using only these facts:\n{facts}", result["draft"])
        return redirect(url_for("view_resume", resume_id=row.id))

    @app.route("/resume/<int:resume_id>")
    @login_required
    def view_resume(resume_id):
        row = own_or_404(Resume, resume_id)
        return render_template("resume_view.html", resume=row, html=render_markdown(row.content))

    @app.route("/resume/<int:resume_id>/download")
    @login_required
    def download_resume(resume_id):
        row = own_or_404(Resume, resume_id)
        return Response(row.content, mimetype="text/markdown",
                        headers={"Content-Disposition": f"attachment; filename=resume-{row.id}.md"})

    @app.route("/resume/<int:resume_id>/delete", methods=["POST"])
    @login_required
    def delete_resume(resume_id):
        db.session.delete(own_or_404(Resume, resume_id))
        db.session.commit()
        return redirect(url_for("resume_builder"))

    # ---------- Syllabus and admin inbox ----------

    @app.route("/course/<course_id>/syllabus")
    @login_required
    def syllabus(course_id):
        return render_template("syllabus.html", course=course_or_404(course_id), course_id=course_id)

    @app.route("/inbox")
    @login_required
    def inbox():
        if not is_admin():
            abort(404)
        return render_template(
            "inbox.html",
            messages=ContactMessage.query.order_by(ContactMessage.id.desc()).limit(100).all(),
            subscribers=Subscriber.query.order_by(Subscriber.id.desc()).all(),
        )

    app.context_processor(lambda: {"is_admin": current_user.is_authenticated and is_admin()})

    # ---------- AI logs and evaluation scores ----------

    @app.route("/ai-logs")
    @login_required
    def ai_logs():
        admin = is_admin()
        query = LLMLog.query if admin else LLMLog.query.filter_by(user_id=current_user.id)
        page = query.order_by(LLMLog.id.desc()).paginate(
            page=request.args.get("page", 1, type=int), per_page=20, error_out=False
        )
        stats = query.with_entities(
            func.count(LLMLog.id), func.count(LLMLog.error), func.avg(LLMLog.latency_ms),
            func.sum(LLMLog.input_tokens), func.sum(LLMLog.output_tokens),
        ).one()
        visible = query.with_entities(LLMLog.trace_id)
        averages = (db.session.query(EvalResult.name, func.avg(EvalResult.score))
                    .filter(EvalResult.trace_id.in_(visible)).group_by(EvalResult.name).all())
        scores = {}
        for row in EvalResult.query.filter(EvalResult.trace_id.in_([log.trace_id for log in page.items])):
            scores.setdefault(row.trace_id, []).append(row)
        return render_template("ai_logs.html", page=page, stats=stats, averages=averages, scores=scores,
                               admin=admin, langfuse=llm.langfuse_enabled())

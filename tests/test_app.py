import os
import sys
import unittest
from unittest.mock import patch

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
# Set before the import so that tests never touch the real database or key.
os.environ["DATABASE_URL"] = "sqlite://"
os.environ["SECRET_KEY"] = "test"
os.environ["GROQ_API_KEY"] = "test"
os.environ["EVAL_ENABLED"] = "0"
# Empty values stop .env from switching on real tracing during tests.
os.environ["LANGFUSE_PUBLIC_KEY"] = ""
os.environ["LANGFUSE_SECRET_KEY"] = ""
os.environ["ADMIN_EMAILS"] = ""

import app as site
import security
import services
from ai import graphs, llm
from langchain_core.language_models.fake_chat_models import FakeListChatModel
from models import ContactMessage, LLMLog, QuizAttempt, Resume, SavedResponse, Subscriber, db


def fake_structured(schema, messages, config=None):
    if schema is graphs.Quiz:
        question = graphs.Question(question="Q?", options=["a", "b", "c", "d"], answer=1, explanation="because")
        return graphs.Quiz(questions=[question] * 5)
    if schema is graphs.QuestionSet:
        question = graphs.OpenQuestion(question="Why?", key_points="secret-key-points")
        return graphs.QuestionSet(questions=[question] * 5)
    if schema is graphs.Marks:
        return graphs.Marks(marks=[graphs.Mark(score=8, feedback="Clear")] * 5)
    if schema is graphs.Summary:
        return graphs.Summary(strengths=["Basics"], gaps=["Depth"], next_steps=["Practise"])
    return graphs.Review(score=90, suggestions=["Add numbers"])

ANSWER = "# Title\\n\\n<script>alert(1)</script><img src=x onerror=alert(1)>\\n\\n- item"


class SiteTest(unittest.TestCase):
    def setUp(self):
        site.app.config.update(TESTING=True, WTF_CSRF_ENABLED=False)
        with site.app.app_context():
            db.drop_all()
            db.create_all()
        services.recent_ai_requests.clear()
        services.daily_ai_requests.clear()
        security.failed_logins.clear()
        self.client = site.app.test_client()

    def register(self, client=None, name="alice"):
        return (client or self.client).post(
            "/register", data={"username": name, "email": f"{name}@example.com", "password": "password123"}
        )

    def test_public_pages_load(self):
        paths = ["/", "/about", "/contact", "/faq", "/privacy", "/terms",
                 "/login", "/register"]
        for path in paths:
            self.assertEqual(self.client.get(path).status_code, 200, path)

    def test_profile_requires_login(self):
        response = self.client.get("/profile")
        self.assertEqual(response.status_code, 302)
        self.assertIn("/login", response.location)

    def test_register_logout_login(self):
        self.assertEqual(self.register().status_code, 302)
        self.assertEqual(self.client.get("/profile").status_code, 200)
        self.client.post("/logout")
        response = self.client.post("/login?next=//evil.example",
                                    data={"email": "alice@example.com", "password": "password123"})
        self.assertEqual(response.location, "/profile")

    @patch.object(llm, "ask", return_value=ANSWER)
    def test_learn_saves_sanitised_history(self, _):
        self.register()
        page = self.client.post("/learn", data={"topic": "Rust"}).get_data(as_text=True)
        self.assertNotIn("<script>alert(1)", page)
        self.assertNotIn("onerror", page)
        with site.app.app_context():
            self.assertEqual(SavedResponse.query.count(), 4)
            first = SavedResponse.query.first().id
        self.assertIn("Rust", self.client.get("/profile").get_data(as_text=True))

        other = site.app.test_client()
        self.register(other, "bob")
        self.assertEqual(other.get(f"/get_response/{first}").status_code, 404)
        self.assertEqual(other.delete(f"/delete_response/{first}").status_code, 404)
        self.assertEqual(self.client.get(f"/get_response/{first}").status_code, 200)
        self.assertEqual(self.client.delete(f"/delete_response/{first}").status_code, 200)

    def test_one_failed_section_keeps_the_others(self):
        def answer(messages, config=None):
            if "roadmap" in messages[-1].content:
                raise llm.AIError("busy")
            return "Some text"

        self.register()
        with patch.object(llm, "ask", side_effect=answer):
            page = self.client.post("/learn", data={"topic": "Rust"})
        self.assertIn("could not be written", page.get_data(as_text=True))
        with site.app.app_context():
            self.assertEqual(SavedResponse.query.count(), 3)

    @patch.object(llm, "ask", side_effect=llm.AIError("AI is down"))
    def test_ai_failure_is_reported_and_not_saved(self, _):
        self.register()
        response = self.client.post("/learn", data={"topic": "Rust"})
        self.assertEqual(response.status_code, 502)
        self.assertIn("could not answer", response.get_data(as_text=True))
        with site.app.app_context():
            self.assertEqual(SavedResponse.query.count(), 0)

    def test_courses_need_a_login(self):
        for path in ["/courses", "/learn", "/resources", "/course/python", "/resume", "/ai-logs", "/quiz/1"]:
            self.assertIn("/login", self.client.get(path).location, path)
        self.assertEqual(self.client.post("/api/tutor", json={}).status_code, 302)
        self.register()
        for path in ["/courses", "/learn", "/resources"] + [f"/course/{c}" for c in site.COURSES_DATA]:
            self.assertEqual(self.client.get(path).status_code, 200, path)

    @patch.object(llm, "ask", return_value=ANSWER)
    def test_tutor_remembers_and_is_limited(self, ask):
        self.register()
        body = {"question": "What is a list?", "course_id": "python"}
        self.assertNotIn("<script", self.client.post("/api/tutor", json=body).get_json()["html"])
        self.client.post("/api/tutor", json=body)
        self.assertEqual(len(ask.call_args.args[0]), 4)  # system, earlier pair, new question
        self.assertIn("What is a list?", self.client.get("/course/python").get_data(as_text=True))
        self.assertEqual(self.client.post("/api/tutor", data="junk").status_code, 400)
        for _ in range(services.AI_REQUESTS_PER_MINUTE - 2):
            self.client.post("/api/tutor", json=body)
        self.assertEqual(self.client.post("/api/tutor", json=body).status_code, 429)
        self.assertEqual(self.client.delete("/api/tutor/python").status_code, 200)

    @patch.object(llm, "ask_structured", side_effect=fake_structured)
    def test_quiz_hides_answers_and_scores(self, _):
        self.register()
        url = self.client.post("/course/python/quiz/1").location
        self.assertNotIn("because", self.client.get(url).get_data(as_text=True))
        self.client.post(url, data={f"q{i}": 1 for i in range(4)} | {"q4": 0})
        self.assertIn("You scored 80%", self.client.get(url).get_data(as_text=True))
        with site.app.app_context():
            self.assertEqual(QuizAttempt.query.one().score, 80)
        self.assertIn("20%", self.client.get("/profile").get_data(as_text=True))
        other = site.app.test_client()
        self.register(other, "bob")
        self.assertEqual(other.get(url).status_code, 404)

    @patch.object(llm, "ask_structured", side_effect=fake_structured)
    @patch.object(llm, "ask", return_value="## Summary\nPython developer")
    def test_resume_keeps_contacts_out_of_prompts(self, ask, _):
        self.register()
        response = self.client.post("/resume", data={
            "full_name": "Test Person", "email": "me@private.dev", "target_role": "Developer",
            "skills": "Python, mail me@private.dev or +91 98765 43210",
        })
        self.assertEqual(response.status_code, 302)
        sent = str(ask.call_args_list)
        for secret in ["me@private.dev", "98765", "Test Person"]:
            self.assertNotIn(secret, sent)
        page = self.client.get(response.location).get_data(as_text=True)
        self.assertIn("me@private.dev", page)
        self.assertIn("90/100", page)
        with site.app.app_context():
            resume_id = Resume.query.one().id
        self.assertEqual(self.client.get(f"/resume/{resume_id}/download").status_code, 200)
        self.client.post(f"/resume/{resume_id}/delete")
        self.assertEqual(self.client.get(response.location).status_code, 404)

    def test_resume_drops_contact_and_empty_sections(self):
        draft = ("## Contact\n*Phone:* [Your Phone]\n\n## Summary\n\n## Skills\n- Python\n\n"
                 "## Education\n*(Information not provided)*")
        self.assertEqual(graphs.tidy(draft), "## Skills\n- Python")

    def test_contact_and_newsletter_are_saved_for_the_admin(self):
        form = {"first_name": "A", "email": "a@example.com", "message": "Hello <b>there</b>"}
        self.assertEqual(self.client.post("/contact", data=form).status_code, 302)
        self.assertEqual(self.client.post("/contact", data=form | {"email": "bad"}).status_code, 400)
        for _ in range(2):
            self.client.post("/subscribe", data={"email": "news@example.com"})
        with site.app.app_context():
            self.assertEqual((ContactMessage.query.count(), Subscriber.query.count()), (1, 1))
        self.register()
        self.assertEqual(self.client.get("/inbox").status_code, 404)
        with patch.dict(os.environ, {"ADMIN_EMAILS": "alice@example.com"}):
            page = self.client.get("/inbox").get_data(as_text=True)
        self.assertIn("news@example.com", page)
        self.assertNotIn("<b>there", page)

    def test_errors_are_explained(self):
        self.assertIn("Page not found", self.client.get("/nope").get_data(as_text=True))
        site.app.config["WTF_CSRF_ENABLED"] = True
        self.assertIn("expired", self.client.post("/learn", data={"topic": "x"}).get_data(as_text=True))

    @patch.object(llm, "ask_structured", side_effect=fake_structured)
    def test_skill_check_scorecard(self, _):
        self.register()
        url = self.client.post("/skill-check", data={"subject": "SAP MM", "level": "Beginner"}).location
        self.assertNotIn("secret-key-points", self.client.get(url).get_data(as_text=True))
        self.assertEqual(self.client.post(url, data={}).status_code, 400)
        self.client.post(url, data={f"a{i}": "because" for i in range(4)})  # one left blank
        page = self.client.get(url).get_data(as_text=True)
        self.assertIn("64%", page)  # four answers at 8/10, the blank one at 0
        self.assertIn("No answer was given.", page)
        self.assertIn("secret-key-points", page)
        other = site.app.test_client()
        self.register(other, "bob")
        self.assertEqual(other.get(url).status_code, 404)

    def test_repeated_wrong_passwords_are_blocked(self):
        self.register()
        self.client.post("/logout")
        login = lambda password: self.client.post("/login", data={"email": "alice@example.com", "password": password})
        for _ in range(security.MAX_FAILED_LOGINS):
            self.assertEqual(login("wrong-pass1").status_code, 200)
        self.assertEqual(login("password123").status_code, 429)

    def test_weak_passwords_and_security_headers(self):
        response = self.client.post("/register", data={"username": "carol", "email": "c@example.com", "password": "abcdefgh"})
        self.assertIn("one number", response.get_data(as_text=True))
        self.assertIn("default-src 'self'", response.headers["Content-Security-Policy"])
        self.assertEqual(response.headers["X-Frame-Options"], "DENY")

    def test_roadmap_is_first_and_retried_if_a_level_is_missing(self):
        calls = []

        def answer(messages, config=None):
            if "roadmap" not in messages[-1].content:
                return "Other"
            calls.append(1)
            return "Beginner only" if len(calls) == 1 else "Beginner, Intermediate, Advanced"

        self.register()
        with patch.object(llm, "ask", side_effect=answer):
            page = self.client.post("/learn", data={"topic": "Rust"}).get_data(as_text=True)
        self.assertEqual(len(calls), 2)
        self.assertLess(page.index('id="content-advisor"'), page.index('id="content-professor"'))

    def test_syllabus(self):
        self.register()
        for course_id in site.COURSES_DATA:
            self.assertEqual(self.client.get(f"/course/{course_id}/syllabus").status_code, 200)

    def test_model_calls_are_logged_per_user(self):
        self.register()
        with patch.object(llm, "build_models", return_value=[FakeListChatModel(responses=["hello there"])]):
            self.client.post("/api/tutor", json={"question": "Logged question", "course_id": "python"})
        with site.app.app_context():
            log = LLMLog.query.one()
            self.assertEqual((log.feature, log.step, log.response), ("tutor", "tutor", "hello there"))
            self.assertIn("Logged question", log.prompt)
        self.assertIn("Logged question", self.client.get("/ai-logs").get_data(as_text=True))
        other = site.app.test_client()
        self.register(other, "bob")
        self.assertNotIn("Logged question", other.get("/ai-logs").get_data(as_text=True))

    def test_course_progress_is_kept(self):
        self.register()
        for _ in range(2):
            self.assertEqual(self.client.post("/course/python/module/1/complete").status_code, 200)
        self.assertEqual(self.client.post("/course/python/module/99/complete").status_code, 404)
        self.assertIn("20%", self.client.get("/profile").get_data(as_text=True))

    def test_posts_without_csrf_token_are_refused(self):
        site.app.config["WTF_CSRF_ENABLED"] = True
        self.assertEqual(self.client.post("/learn", data={"topic": "x"}).status_code, 400)


if __name__ == "__main__":
    unittest.main()

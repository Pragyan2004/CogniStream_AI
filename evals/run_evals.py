"""Run fixed questions through the tutor and score them: python evals/run_evals.py

Uses the real models, so it needs API keys. Exits with 1 if any average is below the threshold.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from ai import evals, graphs, llm  # noqa: E402
from app import app  # noqa: E402

THRESHOLD = 3.5  # out of 5
CASES = [
    ("Python Programming", "What is the difference between a list and a tuple?"),
    ("Web Development", "Why should I use semantic HTML elements?"),
    ("Machine Learning", "Explain overfitting and one way to reduce it."),
    ("Cybersecurity", "What is the difference between hashing and encryption?"),
]

totals = {"relevance": 0, "correctness": 0, "faithfulness": 0}
with app.app_context():
    for course, question in CASES:
        with llm.traced("eval-run") as (trace_id, config):
            answer = graphs.tutor(course, [], question, config)
        verdict = evals.score(trace_id, question, answer)
        for name in totals:
            totals[name] += getattr(verdict, name)
        print(f"{course}: relevance={verdict.relevance} correctness={verdict.correctness} "
              f"faithfulness={verdict.faithfulness}  {verdict.comment}")
if llm.langfuse_enabled():
    from langfuse import get_client

    get_client().flush()

averages = {name: total / len(CASES) for name, total in totals.items()}
print("Averages:", averages)
sys.exit(0 if min(averages.values()) >= THRESHOLD else 1)

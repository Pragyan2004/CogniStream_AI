"""Model access, call logging and Langfuse tracing."""
import logging
import os
import time
import uuid
from contextlib import contextmanager

from langchain_core.callbacks import BaseCallbackHandler
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_groq import ChatGroq

from models import LLMLog, db

logger = logging.getLogger(__name__)
MAX_LOGGED_CHARS = 8000


class AIError(Exception):
    """A failure whose message is safe to show to the visitor."""


def groq_model(name=None):
    if not os.getenv("GROQ_API_KEY"):
        return None
    name = name or os.getenv("GROQ_MODEL", "openai/gpt-oss-120b")
    extra = {"reasoning_effort": "low"} if "gpt-oss" in name else {}
    return ChatGroq(model=name, temperature=0.5, max_tokens=3000, timeout=60, max_retries=0, **extra)


def gemini_model():
    key = os.getenv("GEMINI_API_KEY")
    if not key:
        return None
    name = os.getenv("GEMINI_MODEL", "gemini-3.5-flash-lite")
    return ChatGoogleGenerativeAI(model=name, api_key=key, timeout=60, max_retries=1)


def build_models():
    """Groq answers first, then Gemini, then a smaller Groq model with its own rate limit."""
    backup = groq_model(os.getenv("GROQ_BACKUP_MODEL", "openai/gpt-oss-20b"))
    models = [model for model in (groq_model(), gemini_model(), backup) if model]
    if not models:
        raise AIError("The AI service is not configured: set GROQ_API_KEY or GEMINI_API_KEY.")
    return models


def _chain(runnables):
    chain = runnables[0].with_fallbacks(runnables[1:]) if len(runnables) > 1 else runnables[0]
    # Providers can all be busy for a few seconds, so wait and go round once more.
    return chain.with_retry(stop_after_attempt=2, exponential_jitter_params={"initial": 5})


def ask(messages, config=None):
    try:
        text = _chain(build_models()).invoke(messages, config=config).text
    except AIError:
        raise
    except Exception as error:
        logger.error("Model request failed: %s", error)
        raise AIError("The AI service could not answer. Please try again later.") from error
    if not text.strip():
        raise AIError("The AI service returned an empty answer. Please try again.")
    return str(text)


def ask_structured(schema, messages, config=None):
    try:
        runnables = [model.with_structured_output(schema, method="json_schema") for model in build_models()]
        result = _chain(runnables).invoke(messages, config=config)
    except AIError:
        raise
    except Exception as error:
        logger.error("Model request failed: %s", error)
        raise AIError("The AI service could not answer. Please try again later.") from error
    if result is None:
        raise AIError("The AI service returned an unreadable answer. Please try again.")
    return result


class CallRecorder(BaseCallbackHandler):
    """Collects one record per model call. Saved to the database after the run."""

    def __init__(self):
        self.records = []
        self._open = {}

    def on_chat_model_start(self, serialized, messages, *, run_id, metadata=None, **kwargs):
        metadata = metadata or {}
        prompt = "\n\n".join(f"[{m.type}] {m.text}" for m in messages[0])
        self._open[run_id] = {
            "start": time.perf_counter(),
            "step": metadata.get("langgraph_node"),
            "model": metadata.get("ls_model_name"),
            "prompt": prompt[:MAX_LOGGED_CHARS],
        }

    def _close(self, run_id, **fields):
        record = self._open.pop(run_id, None)
        if record:
            record["latency_ms"] = int((time.perf_counter() - record.pop("start")) * 1000)
            self.records.append({**record, **fields})

    def on_llm_end(self, response, *, run_id, **kwargs):
        generation = response.generations[0][0]
        message = getattr(generation, "message", None)
        usage = getattr(message, "usage_metadata", None) or {}
        text = generation.text
        if not text and getattr(message, "tool_calls", None):
            text = str(message.tool_calls[0]["args"])
        self._close(
            run_id,
            response=str(text)[:MAX_LOGGED_CHARS],
            input_tokens=usage.get("input_tokens"),
            output_tokens=usage.get("output_tokens"),
        )

    def on_llm_error(self, error, *, run_id, **kwargs):
        self._close(run_id, error=str(error)[:1000])


def langfuse_enabled():
    return bool(os.getenv("LANGFUSE_PUBLIC_KEY") and os.getenv("LANGFUSE_SECRET_KEY"))


@contextmanager
def traced(feature, user_id=None):
    """Yields (trace_id, config). Logs every call locally and, if set up, to Langfuse."""
    trace_id = uuid.uuid4().hex
    recorder = CallRecorder()
    callbacks = [recorder]
    scope = None
    if langfuse_enabled():
        try:
            from langfuse import propagate_attributes
            from langfuse.langchain import CallbackHandler

            callbacks.append(CallbackHandler(trace_context={"trace_id": trace_id}))
            scope = propagate_attributes(
                user_id=str(user_id) if user_id else None, trace_name=feature, tags=[feature]
            )
            scope.__enter__()
        except Exception as error:  # tracing must never break the site
            logger.warning("Langfuse is unavailable: %s", error)
    try:
        yield trace_id, {"callbacks": callbacks, "run_name": feature}
    finally:
        if scope:
            scope.__exit__(None, None, None)
        for record in recorder.records:
            db.session.add(LLMLog(trace_id=trace_id, user_id=user_id, feature=feature, **record))
        db.session.commit()

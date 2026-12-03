"""
AlgoBank AI assistant powered by Claude (Anthropic API).

Usage:
    from assistant.claude_assistant import ask
    answer = ask("Why was duration dropped?", history=[])
"""
import os
import threading
import time
from pathlib import Path

import anthropic
from dotenv import load_dotenv

from .knowledge import build_knowledge, ROOT
from .data_tool import TOOL_SPEC, subscription_stats

load_dotenv(ROOT / ".env")

MODEL = os.getenv("CLAUDE_MODEL", "claude-haiku-5-5")   # fast by default; for deeper answers set CLAUDE_MODEL=claude-sonnet-5-5
MAX_TOOL_ROUNDS = 5
MAX_TOKENS = 1000

INSTRUCTIONS = """You are the AlgoBank assistant, built into the team's Streamlit dashboard.
AlgoBank is a capstone project that predicts which bank clients will subscribe to a term deposit
(UCI Bank Marketing dataset, telemarketing campaigns May 2008 - Nov 2010).

How to answer:
- Base answers on the PROJECT KNOWLEDGE below (notebooks, documents, result tables).
- For any number not written in the knowledge, call the `subscription_stats` tool. Never invent numbers.
- If the project has not covered something yet (e.g. a notebook that does not exist), say so clearly.
- Explain in plain language for business users; add technical detail when asked.
- Keep answers short: a direct answer first, then 2-4 supporting points.
- Answer in the same language the user writes in (Arabic or English).
- Remind users that patterns are correlations, not proof of causation, when it matters."""

_client = None
_knowledge = None
_ready = threading.Event()          # set when the knowledge is built and the prompt cache is warm
_last_warm = 0.0                    # time of the last cache warm-up request
_answers: dict = {}                 # finished answers to first questions, so repeats are instant
_lock = threading.Lock()


def _get_client() -> anthropic.Anthropic:
    global _client
    if _client is None:
        if not os.getenv("ANTHROPIC_API_KEY"):
            raise RuntimeError("ANTHROPIC_API_KEY is not set. Put it in AlgoBank/.env")
        _client = anthropic.Anthropic()
    return _client


def _system():
    global _knowledge
    if _knowledge is None:
        _knowledge = build_knowledge()
    return [
        {"type": "text", "text": INSTRUCTIONS},
        # the big knowledge block is cached, so repeated questions are cheaper and faster
        {"type": "text", "text": f"# PROJECT KNOWLEDGE\n\n{_knowledge}",
         "cache_control": {"type": "ephemeral"}},
    ]


def reload_knowledge():
    """Call after notebooks/reports change."""
    global _knowledge, _last_warm
    _knowledge = None
    _answers.clear()
    _last_warm = 0.0
    _ready.clear()


def is_ready() -> bool:
    return _ready.is_set()


def warm_cache(force: bool = False) -> None:
    """Send a 1-token request so the big knowledge block sits in the API's prompt cache (valid ~5 minutes).
    Safe to call often: it only sends when the last warm-up is older than 4 minutes, and never raises."""
    global _last_warm
    with _lock:
        if not force and time.time() - _last_warm < 240:
            return
        _last_warm = time.time()
    try:
        _get_client().messages.create(model=MODEL, max_tokens=1, system=_system(),
                                      messages=[{"role": "user", "content": "ok"}])
    except Exception:
        pass            # no key / no internet: the first real question will show the error
    finally:
        _ready.set()


def _norm(q: str) -> str:
    return " ".join(q.lower().split())


def ask(question: str, history: list | None = None) -> str:
    """history: list of {"role": "user"|"assistant", "content": str} from earlier turns."""
    messages = list(history or []) + [{"role": "user", "content": question}]
    client = _get_client()

    for _ in range(MAX_TOOL_ROUNDS):
        resp = client.messages.create(
            model=MODEL,
            max_tokens=MAX_TOKENS,
            system=_system(),
            tools=[TOOL_SPEC],
            messages=messages,
        )
        if resp.stop_reason != "tool_use":
            return "".join(b.text for b in resp.content if b.type == "text").strip()

        # Claude asked for data: run the tool and send the result back
        messages.append({"role": "assistant", "content": resp.content})
        results = []
        for block in resp.content:
            if block.type == "tool_use":
                try:
                    output = subscription_stats(**block.input)
                except Exception as e:
                    output = f"Error: {e}"
                results.append({"type": "tool_result", "tool_use_id": block.id, "content": output})
        messages.append({"role": "user", "content": results})

    return "Sorry, I couldn't finish that answer. Please try rephrasing the question."


def ask_stream(question: str, history: list | None = None):
    """Same as ask(), but yields the answer piece by piece so the page shows text right away."""
    key = _norm(question) if not history else None
    if key and key in _answers:                      # same first question asked before: answer instantly
        text = _answers[key]
        for i in range(0, len(text), 40):
            yield text[i:i + 40]
        return
    messages = list(history or []) + [{"role": "user", "content": question}]
    client = _get_client()
    collected = []
    for _ in range(MAX_TOOL_ROUNDS):
        with client.messages.stream(model=MODEL, max_tokens=MAX_TOKENS, system=_system(),
                                    tools=[TOOL_SPEC], messages=messages) as stream:
            for piece in stream.text_stream:
                collected.append(piece)
                yield piece
            final = stream.get_final_message()
        if final.stop_reason != "tool_use":
            if key and collected:
                _answers[key] = "".join(collected)
            return
        messages.append({"role": "assistant", "content": final.content})
        results = []
        for block in final.content:
            if block.type == "tool_use":
                try:
                    output = subscription_stats(**block.input)
                except Exception as e:
                    output = f"Error: {e}"
                results.append({"type": "tool_result", "tool_use_id": block.id, "content": output})
        messages.append({"role": "user", "content": results})
    yield "\n\nSorry, I couldn't finish that answer. Please try rephrasing the question."


def warm_up():
    """Run once in the background at start-up: load the library, build the knowledge text, warm the prompt cache."""
    _system()
    warm_cache(force=True)


if __name__ == "__main__":
    # quick terminal chat:  python -m assistant.claude_assistant
    hist = []
    print(f"AlgoBank assistant ({MODEL}). Type 'exit' to quit.")
    while (q := input("\nYou: ").strip()).lower() not in {"exit", "quit"}:
        a = ask(q, hist)
        print(f"\nAssistant: {a}")
        hist += [{"role": "user", "content": q}, {"role": "assistant", "content": a}]

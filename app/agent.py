# ==============================================================================
# agent.py — ProAct Agentic Core
# Uses the google-genai SDK with gemini-2.0-flash.
# Loads GOOGLE_API_KEY from .env automatically. No user input needed.
# ==============================================================================

import os
from typing import List, Dict, Any

from dotenv import load_dotenv
from google import genai
from google.genai import types

load_dotenv()

MODEL = "gemini-2.0-flash"

# ── Client singleton ──────────────────────────────────────────────────────────
_client: genai.Client | None = None

def _get_client() -> genai.Client:
    global _client
    if _client is None:
        api_key = os.getenv("GOOGLE_API_KEY", "")
        if not api_key:
            raise RuntimeError("GOOGLE_API_KEY not found in .env file.")
        _client = genai.Client(api_key=api_key)
    return _client


def _generate(prompt: str, system: str = "") -> str:
    """Core LLM call — returns plain text."""
    cfg = types.GenerateContentConfig(
        system_instruction=system or None,
        temperature=0.75,
        max_output_tokens=600,
    )
    resp = _get_client().models.generate_content(
        model=MODEL, contents=prompt, config=cfg
    )
    return resp.text.strip()


def _friendly_error(e: Exception) -> str:
    """Turn raw exceptions into readable messages."""
    msg = str(e)
    if "429" in msg or "RESOURCE_EXHAUSTED" in msg:
        return (
            "🔴 Gemini API quota temporarily exhausted.\n\n"
            "The free-tier resets automatically. Wait ~1 minute then click "
            "'🔄 Re-run Agent'.\n\n"
            "💡 To avoid limits: enable billing at Google AI Studio."
        )
    if "403" in msg or "API_KEY" in msg or "invalid" in msg.lower():
        return "🔑 Invalid API key — check GOOGLE_API_KEY in your .env file."
    return f"⚠️ Agent error: {msg[:300]}"


# ── Category metadata ─────────────────────────────────────────────────────────

_CATEGORY_CONTEXT = {
    "interview":    "This is a job interview preparation task.",
    "presentation": "This is a presentation or pitch preparation task.",
    "report":       "This is a writing or documentation task.",
    "exam":         "This is an academic exam or test preparation task.",
    "meeting":      "This is a meeting or call preparation task.",
    "deployment":   "This is a software deployment or release task.",
    "assignment":   "This is an academic assignment submission task.",
    "email":        "This is a communication or email drafting task.",
    "review":       "This is a code review or feedback task.",
    "general":      "This is a general productivity task.",
}

_CONTENT_INSTRUCTIONS = {
    "interview":    "Generate 4 likely interview questions with a 1-line answer hint for each.",
    "presentation": "Generate a 5-slide outline: slide title + one key bullet per slide.",
    "report":       "Generate a report structure: title, 4 section headings, 2 key points each.",
    "exam":         "Generate 5 high-probability exam questions with brief model answers.",
    "meeting":      "Generate a meeting agenda: goal, 4 talking points, 1 follow-up action.",
    "deployment":   "Generate a pre-deployment checklist with 6 critical verification items.",
    "assignment":   "Generate an assignment plan: angle, 3 main arguments, conclusion hook.",
    "email":        "Draft a professional email: subject line + concise body (3-4 sentences).",
    "review":       "Generate a code-review checklist covering 6 key areas to inspect.",
    "general":      "Generate an action plan: clear goal, 3 ordered steps, success criterion.",
}


# ── Public Agent Functions ────────────────────────────────────────────────────

def generate_intervention(tasks: List[Dict[str, Any]]) -> str:
    """
    Auto-called on dashboard load. Scans top-5 tasks and returns a sharp
    2-3 sentence intervention about the most at-risk task.
    """
    if not tasks:
        return "No tasks yet. Add your first task to activate ProAct's agentic engine. 🚀"
    try:
        lines = []
        for i, t in enumerate(tasks[:5], 1):
            m = t.get("urgency_meta", {})
            lines.append(
                f"{i}. [{m.get('label', '?')}] {t['title']} — "
                f"{t.get('time_left_str', '?')} | complexity {t.get('complexity', 1)}/5"
            )
        system = (
            "You are ProAct's autonomous intervention engine. "
            "You scan task lists and intervene proactively, before users ask. "
            "Speak in exactly 2-3 sentences. Be direct, urgent, and motivating."
        )
        prompt = (
            f"User's top priority tasks (most urgent first):\n"
            + "\n".join(lines)
            + "\n\nWrite a sharp intervention message about the #1 most at-risk task. "
            "Tell the user what danger they're in and what to do in the next 30 minutes."
        )
        return _generate(prompt, system)
    except Exception as e:
        return _friendly_error(e)


def suggest_micro_steps(task: Dict[str, Any]) -> str:
    """Returns 4 numbered, immediately-actionable micro-steps + a Quick Win tip."""
    try:
        m = task.get("urgency_meta", {})
        category_ctx = _CATEGORY_CONTEXT.get(task.get("category", "general"), "")
        system = (
            f"You are ProAct, an elite AI productivity crisis coach. {category_ctx} "
            "Be sharp and immediately actionable. No filler words."
        )
        prompt = (
            f'Task: "{task.get("title", "Untitled")}"\n'
            f'Details: {task.get("description", "No details.")}\n'
            f'Urgency: {m.get("label", "?")} | Time Left: {task.get("time_left_str", "?")}\n'
            f'Complexity: {task.get("complexity", 1)}/5\n\n'
            "Generate EXACTLY 4 numbered micro-steps the user should do RIGHT NOW, "
            "each completable in under 15 minutes. "
            "End with: Quick Win — one sentence tip for instant momentum."
        )
        return _generate(prompt, system)
    except Exception as e:
        return _friendly_error(e)


def generate_smart_content(task: Dict[str, Any]) -> str:
    """
    Proactively generates category-specific content:
    interview questions, slide outlines, email drafts, checklists, etc.
    ProAct's core differentiator — does the work before you ask.
    """
    category = task.get("category", "general")
    instruction = _CONTENT_INSTRUCTIONS.get(category, _CONTENT_INSTRUCTIONS["general"])
    try:
        system = (
            "You are ProAct's proactive content engine. "
            "Generate professional, structured preparatory material. "
            "Output is immediately usable."
        )
        prompt = (
            f'Task: "{task.get("title", "Untitled")}"\n'
            f'Category: {category}\n'
            f'Details: {task.get("description", "No details.")}\n'
            f'Time Left: {task.get("time_left_str", "?")}\n\n'
            f'{instruction}\n\n'
            "Be specific, practical, and formatted for quick scanning."
        )
        return _generate(prompt, system)
    except Exception as e:
        return _friendly_error(e)

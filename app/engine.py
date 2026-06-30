# ==============================================================================
# engine.py — ProAct Urgency Rule Engine
# Scores tasks by time-to-deadline × complexity. Fully self-contained.
# ==============================================================================

from datetime import datetime, timezone
from typing import List, Dict, Any

# Task categories auto-detected from title keywords
CATEGORY_KEYWORDS = {
    "interview":     ["interview", "hr round", "technical round", "coding test"],
    "presentation":  ["presentation", "pitch", "demo", "slides", "deck"],
    "report":        ["report", "document", "documentation", "write-up", "essay"],
    "exam":          ["exam", "test", "quiz", "assessment", "mcq"],
    "meeting":       ["meeting", "standup", "call", "sync", "conference"],
    "deployment":    ["deploy", "release", "launch", "ship", "production"],
    "assignment":    ["assignment", "homework", "submit", "submission"],
    "email":         ["email", "reply", "respond", "message", "draft"],
    "review":        ["review", "code review", "pr", "pull request", "feedback"],
    "general":       [],
}

CATEGORY_ICONS = {
    "interview":    "🎯",
    "presentation": "📊",
    "report":       "📝",
    "exam":         "📚",
    "meeting":      "🤝",
    "deployment":   "🚀",
    "assignment":   "✏️",
    "email":        "📧",
    "review":       "🔍",
    "general":      "📌",
}


def detect_category(title: str) -> str:
    """Auto-detect task category from title keywords."""
    title_lower = title.lower()
    for category, keywords in CATEGORY_KEYWORDS.items():
        if any(kw in title_lower for kw in keywords):
            return category
    return "general"


def hours_remaining(deadline: datetime) -> float:
    """Return hours until deadline — negative means overdue."""
    now = datetime.now(timezone.utc)
    if deadline.tzinfo is None:
        deadline = deadline.replace(tzinfo=timezone.utc)
    return (deadline.astimezone(timezone.utc) - now).total_seconds() / 3600.0


def calculate_urgency(task: Dict[str, Any]) -> float:
    """
    Urgency Score Formula:
      - duration_hrs = estimated time it takes to do the task
      - buffer_hrs = hours_until_deadline - duration_hrs
      - If buffer <= 0 (overdue or must start now): 999 + |buffer| × 10
      - If upcoming: (24 / buffer) × complexity
    """
    h_total = hours_remaining(task["deadline"])
    duration_hrs = task.get("duration_mins", 30) / 60.0
    h_buffer = h_total - duration_hrs
    
    complexity = int(task.get("complexity", 1))
    
    if h_buffer <= 0:
        return round(999.0 + abs(h_buffer) * 10.0, 2)
    return round((24.0 / max(h_buffer, 0.01)) * complexity, 2)


def get_urgency_meta(score: float, h: float) -> Dict[str, str]:
    """Return label, color hex, and CSS class for a given urgency score."""
    if score >= 999:
        return {"label": "OVERDUE",   "color": "#ef4444", "glow": "rgba(239,68,68,0.4)",   "emoji": "🔴"}
    if score >= 12:
        return {"label": "CRITICAL",  "color": "#f97316", "glow": "rgba(249,115,22,0.35)", "emoji": "🟠"}
    if score >= 3:
        return {"label": "HIGH",      "color": "#eab308", "glow": "rgba(234,179,8,0.3)",   "emoji": "🟡"}
    if score >= 0.8:
        return {"label": "MEDIUM",    "color": "#22c55e", "glow": "rgba(34,197,94,0.25)",  "emoji": "🟢"}
    return     {"label": "LOW",       "color": "#6b7280", "glow": "rgba(107,114,128,0.2)", "emoji": "⚪"}


def format_time_left(h: float) -> str:
    """Human-readable time remaining string."""
    if h < 0:
        ah = abs(h)
        if ah < 1:   return f"{int(ah*60)}m overdue"
        if ah < 24:  return f"{ah:.1f}h overdue"
        return f"{ah/24:.1f}d overdue"
    if h < 1:    return f"{int(h*60)}m left"
    if h < 24:   return f"{h:.1f}h left"
    return f"{h/24:.1f}d left"


def prioritize_tasks(tasks: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    """
    Enrich every task with computed metadata and return sorted by urgency desc.
    Added fields: urgency_score, urgency_meta, time_left_str, category, category_icon
    """
    enriched = []
    for task in tasks:
        score = calculate_urgency(task)
        h_total = hours_remaining(task["deadline"])
        duration_hrs = task.get("duration_mins", 30) / 60.0
        h_buffer = h_total - duration_hrs
        
        meta = get_urgency_meta(score, h_buffer)
        category = detect_category(task["title"])
        enriched.append({
            **task,
            "urgency_score":   score,
            "urgency_meta":    meta,
            "time_left_str":   f"{format_time_left(h_total)}",
            "hours_remaining": h_total,
            "category":        category,
            "category_icon":   CATEGORY_ICONS[category],
        })
    return sorted(enriched, key=lambda t: t["urgency_score"], reverse=True)

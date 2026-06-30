# ==============================================================================
# app.py — ProAct Main Dashboard
# Run: python -m streamlit run app.py
# API key is loaded automatically from .env — no UI prompting needed.
# ==============================================================================

import sys
import uuid
from pathlib import Path
from datetime import datetime, timezone, timedelta

import streamlit as st

sys.path.insert(0, str(Path(__file__).parent))

from app.engine import prioritize_tasks
from app.agent import generate_intervention, suggest_micro_steps, generate_smart_content
from app.ui_components import (
    configure_page, render_header, render_sidebar_brand,
    render_task_card, render_intervention_banner,
    render_agent_content, render_empty_state, section_title,
)

# ── Page config (must be first Streamlit call) ────────────────────────────────
configure_page()


# ── Session State Bootstrap ───────────────────────────────────────────────────
def _init_state():
    defaults = {
        "tasks":        [],      # raw task dicts
        "prioritized":  [],      # enriched + sorted
        "intervention": "",      # agent's top-level message
        "micro_steps":  {},      # task_id → micro-steps text
        "smart_content": {},     # task_id → smart content text
        "active_tab":   0,
    }
    for k, v in defaults.items():
        if k not in st.session_state:
            st.session_state[k] = v

_init_state()


# ── Helpers ───────────────────────────────────────────────────────────────────
def _refresh():
    """Re-rank tasks and clear stale agent cache."""
    st.session_state.prioritized  = prioritize_tasks(st.session_state.tasks)
    st.session_state.intervention  = ""
    st.session_state.micro_steps   = {}
    st.session_state.smart_content = {}


def _get_intervention():
    if not st.session_state.intervention and st.session_state.prioritized:
        with st.spinner(""):
            st.session_state.intervention = generate_intervention(st.session_state.prioritized)
    return st.session_state.intervention


def _get_micro_steps(task):
    tid = task["id"]
    if tid not in st.session_state.micro_steps:
        with st.spinner("Agent is preparing micro-steps…"):
            st.session_state.micro_steps[tid] = suggest_micro_steps(task)
    return st.session_state.micro_steps[tid]


def _get_smart_content(task):
    tid = task["id"]
    if tid not in st.session_state.smart_content:
        with st.spinner("Agent is generating resources…"):
            st.session_state.smart_content[tid] = generate_smart_content(task)
    return st.session_state.smart_content[tid]


# ─────────────────────────────────────────────────────────────────────────────
# SIDEBAR
# ─────────────────────────────────────────────────────────────────────────────
with st.sidebar:
    render_sidebar_brand()

    st.markdown("### ➕ &nbsp;Add New Task")

    with st.form("task_form", clear_on_submit=True):
        title = st.text_input("Task Title *", placeholder="e.g. Submit project report")
        description = st.text_area(
            "Description",
            placeholder="Brief context — the agent uses this to generate relevant resources.",
            height=80,
        )

        col_d, col_t, col_dur = st.columns([1, 1, 1])
        with col_d:
            today = datetime.now().date()
            deadline_date = st.date_input("Date *", value=today, min_value=today)
        with col_t:
            deadline_time = st.time_input("Time *", value=datetime.now().time(), step=3600)
        with col_dur:
            duration = st.selectbox(
                "Duration", 
                [15, 20, 30, 45, 60, 90, 120, 180, 240, 300, 360], 
                format_func=lambda x: f"{x} min", 
                index=2
            )

        complexity = st.select_slider(
            "Complexity",
            options=[1, 2, 3, 4, 5],
            value=2,
            format_func=lambda x: ["Easy", "Moderate", "Hard", "Very Hard", "Expert"][x - 1],
        )

        submitted = st.form_submit_button("⚡  Add Task  →", use_container_width=True)

        if submitted:
            if not title.strip():
                st.error("Task title is required.")
            else:
                combined = datetime.combine(deadline_date, deadline_time)
                combined_utc = combined.replace(tzinfo=timezone.utc)
                st.session_state.tasks.append({
                    "id":          str(uuid.uuid4()),
                    "title":       title.strip(),
                    "description": description.strip() or "",
                    "deadline":    combined_utc,
                    "complexity":  complexity,
                    "duration_mins": duration,
                })
                _refresh()
                st.success(f"✅ Task added!", icon="⚡")
                st.rerun()

    st.markdown("---")

    # ── Quick demo tasks ──────────────────────────────────────────────────────
    st.markdown("##### 🎮 &nbsp;Demo Mode")
    st.caption("Load sample tasks to see ProAct in action instantly.")

    if st.button("Load Demo Tasks", use_container_width=True):
        now = datetime.now(timezone.utc)
        demo_tasks = [
            {
                "id":          str(uuid.uuid4()),
                "title":       "Prepare for Technical Interview",
                "description": "Backend engineering role at a top startup. Covers DSA, system design, and Python.",
                "deadline":    now + timedelta(hours=3),
                "complexity":  4,
                "duration_mins": 120,
            },
            {
                "id":          str(uuid.uuid4()),
                "title":       "Submit Hackathon Project",
                "description": "Final submission for Vibe 2 Ship hackathon. Needs README, demo video, and live URL.",
                "deadline":    now + timedelta(hours=6),
                "complexity":  5,
                "duration_mins": 240,
            },
            {
                "id":          str(uuid.uuid4()),
                "title":       "Send Project Report to Manager",
                "description": "Weekly progress report covering sprint goals, blockers, and next steps.",
                "deadline":    now + timedelta(hours=1),
                "complexity":  2,
                "duration_mins": 30,
            },
            {
                "id":          str(uuid.uuid4()),
                "title":       "Prepare Client Presentation Slides",
                "description": "Q3 roadmap pitch for the enterprise client. 10 slides covering strategy and ROI.",
                "deadline":    now + timedelta(hours=8),
                "complexity":  3,
                "duration_mins": 90,
            },
            {
                "id":          str(uuid.uuid4()),
                "title":       "Deploy Hotfix to Production",
                "description": "Critical authentication bug affecting 20% of users. Fix is ready, needs deployment.",
                "deadline":    now + timedelta(minutes=45),
                "complexity":  3,
                "duration_mins": 45,
            },
        ]
        st.session_state.tasks = demo_tasks
        _refresh()
        st.rerun()

    st.markdown("---")

    # ── Task management ───────────────────────────────────────────────────────
    if st.session_state.tasks:
        st.markdown("##### 🗂️ &nbsp;Task Management")
        task_names = [t["title"] for t in st.session_state.tasks]
        to_remove = st.selectbox("Remove a task:", ["— select —"] + task_names, key="remove_sel")
        if to_remove != "— select —":
            if st.button(f"🗑️ Remove", use_container_width=True):
                st.session_state.tasks = [t for t in st.session_state.tasks if t["title"] != to_remove]
                _refresh()
                st.rerun()

        st.markdown("")
        if st.button("🧹 Clear All Tasks", use_container_width=True):
            st.session_state.tasks = []
            st.session_state.prioritized = []
            st.session_state.intervention = ""
            st.session_state.micro_steps = {}
            st.session_state.smart_content = {}
            st.rerun()


# ─────────────────────────────────────────────────────────────────────────────
# MAIN DASHBOARD
# ─────────────────────────────────────────────────────────────────────────────
render_header()

if not st.session_state.prioritized:
    render_empty_state()
    st.stop()

tasks = st.session_state.prioritized

# ── Metrics ───────────────────────────────────────────────────────────────────
total    = len(tasks)
overdue  = sum(1 for t in tasks if t["urgency_meta"]["label"] == "OVERDUE")
critical = sum(1 for t in tasks if t["urgency_meta"]["label"] == "CRITICAL")
top_task = tasks[0]["title"][:28] + "…" if len(tasks[0]["title"]) > 28 else tasks[0]["title"]

c1, c2, c3, c4 = st.columns(4)
c1.metric("📋  Total Tasks",      total)
c2.metric("🔴  Overdue",          overdue,  delta=f"-{overdue} need action" if overdue else None, delta_color="inverse")
c3.metric("🟠  Critical (< 2h)",  critical)
c4.metric("⚡  Most Urgent",       top_task)

st.markdown("<div style='height:28px'></div>", unsafe_allow_html=True)

# ── Agent Intervention Banner (auto-runs, no button needed) ───────────────────
intervention_text = _get_intervention()
render_intervention_banner(intervention_text)

col_refresh, _ = st.columns([1, 5])
with col_refresh:
    if st.button("🔄 Re-run Agent"):
        st.session_state.intervention = ""
        st.rerun()

st.markdown("<div style='height:20px'></div>", unsafe_allow_html=True)

# ── Main Two-Panel Layout ─────────────────────────────────────────────────────
left, right = st.columns([1.05, 1], gap="large")

# ── LEFT: Prioritised Task List ───────────────────────────────────────────────
with left:
    section_title(
        "📋", "Prioritised Tasks",
        f"{total} task{'s' if total != 1 else ''} · sorted by urgency score"
    )
    for i, task in enumerate(tasks, 1):
        render_task_card(task, i)

# ── RIGHT: Agent Intelligence Panel ──────────────────────────────────────────
with right:
    section_title(
        "🤖", "Agent Intelligence",
        "Select a task — the agent instantly generates tailored resources"
    )

    # Task selector
    task_options = [f"{t['category_icon']} {t['title']}" for t in tasks]
    selected_label = st.selectbox(
        "Analyse task:", task_options, key="agent_task_sel",
        label_visibility="collapsed"
    )
    selected_idx   = task_options.index(selected_label)
    selected_task  = tasks[selected_idx]
    meta           = selected_task["urgency_meta"]

    # Tabs: Micro-steps | Smart Content
    tab_steps, tab_content = st.tabs(["⚡  Action Steps", "📦  Smart Resources"])

    with tab_steps:
        st.markdown(
            f"<div style='color:#64748b; font-size:0.8rem; margin-bottom:8px;'>"
            f"4 immediate micro-steps for "
            f"<b style='color:#c4b5fd;'>{selected_task['title']}</b>"
            f"</div>",
            unsafe_allow_html=True,
        )
        steps_text = _get_micro_steps(selected_task)
        render_agent_content(
            "Agent Micro-Steps", "⚡", steps_text, meta["color"]
        )
        if st.button("♻️ Regenerate Steps", key="regen_steps"):
            st.session_state.micro_steps.pop(selected_task["id"], None)
            st.rerun()

    with tab_content:
        cat_desc = {
            "interview":    "Auto-generated practice questions",
            "presentation": "Slide outline",
            "report":       "Document structure",
            "exam":         "Practice questions",
            "meeting":      "Meeting agenda",
            "deployment":   "Pre-deploy checklist",
            "assignment":   "Assignment plan",
            "email":        "Email draft",
            "review":       "Review checklist",
            "general":      "Action plan",
        }
        category  = selected_task.get("category", "general")
        cat_icon  = selected_task.get("category_icon", "📌")
        desc_text = cat_desc.get(category, "Resources")

        st.markdown(
            f"<div style='color:#64748b; font-size:0.8rem; margin-bottom:8px;'>"
            f"{cat_icon} &nbsp;{desc_text} for "
            f"<b style='color:#c4b5fd;'>{selected_task['title']}</b>"
            f"</div>",
            unsafe_allow_html=True,
        )
        content_text = _get_smart_content(selected_task)
        render_agent_content(
            f"Smart Resources · {category.title()}", cat_icon, content_text, "#ec4899"
        )
        if st.button("♻️ Regenerate Resources", key="regen_content"):
            st.session_state.smart_content.pop(selected_task["id"], None)
            st.rerun()


# ── Footer ────────────────────────────────────────────────────────────────────
st.markdown("<div style='height:40px'></div>", unsafe_allow_html=True)
st.markdown("""
<div style="
    text-align:center; color:#64748b; font-size:0.85rem;
    padding:24px 0; border-top:1px solid rgba(124,58,237,0.15);
    line-height:1.6;
">
    <div style="margin-bottom:6px;">
        ⚡ <b style="color:#e2e8f0;">ProAct</b> &nbsp;·&nbsp;
        Vibe 2 Ship Hackathon &nbsp;·&nbsp; "The Last-Minute Life Saver"
    </div>
    <div>
        Powered by <b style="color:#e2e8f0;">Gemini + LangChain</b> &nbsp;·&nbsp;
        Designed and developed by <b style="color:#c4b5fd;">Aniruddh Joshi</b>
    </div>
</div>
""", unsafe_allow_html=True)

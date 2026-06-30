# ==============================================================================
# ui_components.py — ProAct Premium UI Component Library
# All styles, cards, banners, and layout helpers. Dark glassmorphism theme.
# ==============================================================================

import streamlit as st
from typing import Dict, Any
import textwrap


# ──────────────────────────────────────────────────────────────────────────────
# GLOBAL CSS — injected once at startup
# ──────────────────────────────────────────────────────────────────────────────

GLOBAL_CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700;800;900&display=swap');

/* ── Reset & Base ─────────────────────────────────────────────────── */
*, *::before, *::after { box-sizing: border-box; }

html, body, [class*="css"], .stApp {
    font-family: 'Inter', -apple-system, sans-serif !important;
    background: #07070f !important;
    color: #e2e8f0 !important;
}

/* ── App Background ───────────────────────────────────────────────── */
.stApp {
    background: radial-gradient(ellipse at 20% 50%, rgba(124,58,237,0.06) 0%, transparent 60%),
                radial-gradient(ellipse at 80% 20%, rgba(139,92,246,0.05) 0%, transparent 50%),
                radial-gradient(ellipse at 60% 80%, rgba(236,72,153,0.04) 0%, transparent 50%),
                #07070f !important;
}

/* ── Sidebar ──────────────────────────────────────────────────────── */
section[data-testid="stSidebar"] {
    background: rgba(10,10,20,0.97) !important;
    border-right: 1px solid rgba(124,58,237,0.2) !important;
}
section[data-testid="stSidebar"] > div { padding-top: 0 !important; }

/* ── Hide Streamlit chrome ────────────────────────────────────────── */
#MainMenu, footer { visibility: hidden; }
header { background: transparent !important; }
.stDeployButton { display: none; }

/* ── Inputs ───────────────────────────────────────────────────────── */
.stTextInput > div > div > input,
.stTextArea > div > div > textarea,
.stSelectbox > div > div,
.stDateInput > div > div > input,
.stTimeInput > div > div > input {
    background: rgba(255,255,255,0.04) !important;
    border: 1px solid rgba(124,58,237,0.25) !important;
    border-radius: 10px !important;
    color: #e2e8f0 !important;
    font-family: 'Inter', sans-serif !important;
    transition: border-color 0.2s !important;
}
.stTextInput > div > div > input:focus,
.stTextArea > div > div > textarea:focus {
    border-color: rgba(139,92,246,0.7) !important;
    box-shadow: 0 0 0 3px rgba(139,92,246,0.12) !important;
}

/* ── Slider ───────────────────────────────────────────────────────── */
.stSlider > div > div > div { background: rgba(139,92,246,0.3) !important; }
.stSlider > div > div > div > div { background: #8b5cf6 !important; }

/* ── Buttons ──────────────────────────────────────────────────────── */
.stButton > button {
    background: linear-gradient(135deg, #7c3aed, #8b5cf6) !important;
    color: #fff !important;
    border: none !important;
    border-radius: 10px !important;
    font-weight: 600 !important;
    font-family: 'Inter', sans-serif !important;
    padding: 0.5rem 1.2rem !important;
    transition: all 0.2s ease !important;
    box-shadow: 0 4px 15px rgba(124,58,237,0.3) !important;
}
.stButton > button:hover {
    transform: translateY(-1px) !important;
    box-shadow: 0 6px 20px rgba(124,58,237,0.45) !important;
}
.stButton > button:active { transform: translateY(0) !important; }

/* ── Form submit button ───────────────────────────────────────────── */
.stFormSubmitButton > button {
    background: linear-gradient(135deg, #7c3aed, #a855f7) !important;
    width: 100% !important;
    padding: 0.65rem !important;
    font-size: 0.95rem !important;
}

/* ── Tabs ─────────────────────────────────────────────────────────── */
.stTabs [data-baseweb="tab-list"] {
    background: rgba(255,255,255,0.03) !important;
    border-radius: 12px !important;
    padding: 4px !important;
    border: 1px solid rgba(124,58,237,0.15) !important;
    gap: 4px !important;
}
.stTabs [data-baseweb="tab"] {
    border-radius: 8px !important;
    color: #94a3b8 !important;
    font-weight: 500 !important;
    font-family: 'Inter', sans-serif !important;
}
.stTabs [aria-selected="true"] {
    background: rgba(124,58,237,0.25) !important;
    color: #c4b5fd !important;
}

/* ── Metric cards ─────────────────────────────────────────────────── */
[data-testid="stMetric"], [data-testid="metric-container"] {
    background: rgba(255,255,255,0.03) !important;
    border: 1px solid rgba(124,58,237,0.15) !important;
    border-radius: 14px !important;
    padding: 16px 20px !important;
    transition: border-color 0.3s !important;
}
[data-testid="stMetric"]:hover, [data-testid="metric-container"]:hover {
    border-color: rgba(139,92,246,0.35) !important;
}
[data-testid="stMetric"] label, [data-testid="metric-container"] label, [data-testid="stMetricLabel"] {
    color: #94a3b8 !important;
    font-size: 0.78rem !important;
    letter-spacing: 0.06em !important;
    text-transform: uppercase !important;
    font-weight: 600 !important;
}
[data-testid="stMetric"] [data-testid="stMetricValue"], [data-testid="metric-container"] [data-testid="stMetricValue"], div[data-testid="stMetricValue"] {
    color: #f8fafc !important;
    font-size: 2rem !important;
    font-weight: 800 !important;
}

/* ── Hide form submit hints ───────────────────────────────────────── */
[data-testid="InputInstructions"], .st-emotion-cache-1r6slb0, .st-emotion-cache-1629p8f { 
    display: none !important; 
}

/* ── Spinner ──────────────────────────────────────────────────────── */
.stSpinner > div { border-top-color: #8b5cf6 !important; }

/* ── Scrollbar ────────────────────────────────────────────────────── */
::-webkit-scrollbar { width: 6px; height: 6px; }
::-webkit-scrollbar-track { background: transparent; }
::-webkit-scrollbar-thumb { background: rgba(124,58,237,0.3); border-radius: 3px; }
::-webkit-scrollbar-thumb:hover { background: rgba(139,92,246,0.5); }

/* ── Select box ───────────────────────────────────────────────────── */
.stSelectbox [data-baseweb="select"] > div {
    background: rgba(255,255,255,0.04) !important;
    border: 1px solid rgba(124,58,237,0.25) !important;
    border-radius: 10px !important;
}

/* ── Labels ───────────────────────────────────────────────────────── */
label[data-testid="stWidgetLabel"] p,
.stTextInput label, .stTextArea label,
.stDateInput label, .stTimeInput label,
.stSlider label, .stSelectbox label {
    color: #94a3b8 !important;
    font-size: 0.82rem !important;
    font-weight: 500 !important;
    letter-spacing: 0.03em !important;
}

/* ── Divider ──────────────────────────────────────────────────────── */
hr { border-color: rgba(124,58,237,0.15) !important; }

/* ── Alert/info boxes ─────────────────────────────────────────────── */
.stAlert { border-radius: 10px !important; }

/* ── Pulse animation for OVERDUE ──────────────────────────────────── */
@keyframes pulse-red {
    0%, 100% { box-shadow: 0 0 0 0 rgba(239,68,68,0.4); }
    50%       { box-shadow: 0 0 0 8px rgba(239,68,68,0); }
}
@keyframes pulse-orange {
    0%, 100% { box-shadow: 0 0 0 0 rgba(249,115,22,0.3); }
    50%       { box-shadow: 0 0 0 6px rgba(249,115,22,0); }
}
@keyframes fade-in {
    from { opacity: 0; transform: translateY(8px); }
    to   { opacity: 1; transform: translateY(0); }
}
.proact-animate { animation: fade-in 0.4s ease forwards; }
</style>
"""

# ──────────────────────────────────────────────────────────────────────────────
# PAGE CONFIG
# ──────────────────────────────────────────────────────────────────────────────

def configure_page():
    st.set_page_config(
        page_title="ProAct — Last-Minute Life Saver",
        page_icon="⚡",
        layout="wide",
        initial_sidebar_state="expanded",
    )
    st.markdown(GLOBAL_CSS, unsafe_allow_html=True)


# ──────────────────────────────────────────────────────────────────────────────
# HEADER
# ──────────────────────────────────────────────────────────────────────────────

def render_header():
    st.markdown(textwrap.dedent("""
    <div class="proact-animate" style="
        padding: 50px 0 40px 0;
        border-bottom: 1px solid rgba(124,58,237,0.15);
        margin-bottom: 40px;
        text-align: center;
        background: radial-gradient(circle at top, rgba(124,58,237,0.05), transparent 60%);
        border-radius: 20px;
    ">
        <div style="display:inline-flex; align-items:center; justify-content:center; gap:20px; margin-bottom:16px;">
            <div style="
                width:64px; height:64px;
                background: linear-gradient(135deg,#7c3aed,#ec4899);
                border-radius:18px;
                display:flex; align-items:center; justify-content:center;
                font-size:32px;
                box-shadow: 0 10px 40px rgba(124,58,237,0.6);
            ">⚡</div>
            <div style="text-align: left;">
                <div style="
                    font-size:3.5rem; font-weight:900; letter-spacing:-0.04em;
                    background: linear-gradient(90deg, #c4b5fd 0%, #a78bfa 30%, #f472b6 100%);
                    -webkit-background-clip:text; -webkit-text-fill-color:transparent;
                    line-height:1;
                ">ProAct</div>
                <div style="color:#94a3b8; font-size:1rem; font-weight:600; letter-spacing:0.2em; text-transform:uppercase; margin-top: 6px;">
                    Last-Minute Life Saver
                </div>
            </div>
        </div>
        <p style="color:#94a3b8; font-size:1.15rem; margin:20px auto 0 auto; max-width:700px; line-height:1.6; font-weight: 400;">
            Your AI doesn't wait for instructions. It scans your deadlines, scores urgency in real-time,
            and proactively generates the work you need — before you ask.
        </p>
    </div>
    """), unsafe_allow_html=True)


# ──────────────────────────────────────────────────────────────────────────────
# SIDEBAR BRANDING
# ──────────────────────────────────────────────────────────────────────────────

def render_sidebar_brand():
    st.markdown(textwrap.dedent("""
    <div style="padding:24px 0 20px 0; text-align:center; border-bottom:1px solid rgba(124,58,237,0.15); margin-bottom:20px;">
        <div style="
            display:inline-flex; align-items:center; justify-content:center;
            width:48px; height:48px;
            background:linear-gradient(135deg,#7c3aed,#ec4899);
            border-radius:14px;
            font-size:24px;
            box-shadow:0 6px 20px rgba(124,58,237,0.45);
            margin-bottom:10px;
        ">⚡</div>
        <div style="
            font-size:1.35rem; font-weight:800; letter-spacing:-0.02em;
            background:linear-gradient(90deg,#c4b5fd,#f472b6);
            -webkit-background-clip:text; -webkit-text-fill-color:transparent;
        ">ProAct</div>
        <div style="color:#475569; font-size:0.7rem; letter-spacing:0.1em; text-transform:uppercase; margin-top:2px;">
            Last-Minute Life Saver
        </div>
    </div>
    """), unsafe_allow_html=True)


# ──────────────────────────────────────────────────────────────────────────────
# URGENCY BADGE (inline HTML span)
# ──────────────────────────────────────────────────────────────────────────────

def urgency_badge(meta: Dict) -> str:
    color = meta.get("color", "#6b7280")
    label = meta.get("label", "LOW")
    emoji = meta.get("emoji", "⚪")
    return (
        f'<span style="'
        f'background:{color}20; color:{color}; border:1px solid {color}55;'
        f'border-radius:20px; padding:3px 12px; font-size:0.72rem; font-weight:700;'
        f'letter-spacing:0.08em; white-space:nowrap;'
        f'">{emoji} {label}</span>'
    )


# ──────────────────────────────────────────────────────────────────────────────
# TASK CARD
# ──────────────────────────────────────────────────────────────────────────────

def render_task_card(task: Dict[str, Any], rank: int):
    meta   = task.get("urgency_meta", {})
    color  = meta.get("color", "#6b7280")
    glow   = meta.get("glow", "transparent")
    label  = meta.get("label", "LOW")
    score  = task.get("urgency_score", 0.0)
    tl     = task.get("time_left_str", "?")
    icon   = task.get("category_icon", "📌")
    dl     = task["deadline"].strftime("%d %b %Y · %H:%M")
    pulse  = 'animation:pulse-red 2s infinite;' if label == "OVERDUE" else (
             'animation:pulse-orange 2.5s infinite;' if label == "CRITICAL" else "")

    st.markdown(textwrap.dedent(f"""
    <div class="proact-animate" style="
        border-left: 3px solid {color};
        background: rgba(255,255,255,0.025);
        backdrop-filter: blur(10px);
        border-radius: 14px;
        padding: 18px 20px;
        margin-bottom: 12px;
        {pulse}
        transition: all 0.2s;
    ">
        <div style="display:flex; justify-content:space-between; align-items:flex-start; flex-wrap:wrap; gap:8px;">
            <div style="display:flex; align-items:center; gap:10px; flex:1; min-width:0;">
                <div style="
                    width:34px; height:34px; border-radius:10px; flex-shrink:0;
                    background:{color}18; border:1px solid {color}35;
                    display:flex; align-items:center; justify-content:center; font-size:16px;
                ">{icon}</div>
                <div style="min-width:0;">
                    <div style="font-size:0.97rem; font-weight:700; color:#f1f5f9; margin-bottom:2px;
                                white-space:nowrap; overflow:hidden; text-overflow:ellipsis;">
                        #{rank} &nbsp;{task['title']}
                    </div>
                    <div style="font-size:0.8rem; color:#64748b;">
                        {task.get('description','') or 'No description provided.'}
                    </div>
                </div>
            </div>
            {urgency_badge(meta)}
        </div>

        <div style="
            display:flex; flex-wrap:wrap; gap:16px;
            margin-top:14px; padding-top:12px;
            border-top:1px solid rgba(255,255,255,0.05);
            font-size:0.78rem; color:#64748b;
        ">
            <span>🗓️ &nbsp;<span style="color:#94a3b8;">{dl}</span></span>
            <span>⏱️ &nbsp;<span style="color:{color}; font-weight:600;">{tl}</span></span>
            <span>⚙️ &nbsp;<span style="color:#94a3b8;">Complexity {task.get('complexity',1)}/5</span></span>
            <span style="margin-left:auto;">
                📊 Score &nbsp;<span style="color:{color}; font-weight:700;">{score:.1f}</span>
            </span>
        </div>
    </div>
    """), unsafe_allow_html=True)


# ──────────────────────────────────────────────────────────────────────────────
# AGENT INTERVENTION BANNER
# ──────────────────────────────────────────────────────────────────────────────

def render_intervention_banner(message: str):
    st.markdown(textwrap.dedent(f"""
    <div class="proact-animate" style="
        background: linear-gradient(135deg,
            rgba(124,58,237,0.12) 0%,
            rgba(168,85,247,0.08) 50%,
            rgba(236,72,153,0.06) 100%
        );
        border: 1px solid rgba(139,92,246,0.35);
        border-radius: 16px;
        padding: 20px 24px;
        margin-bottom: 24px;
        position: relative;
        overflow: hidden;
    ">
        <div style="
            position:absolute; top:0; right:0; width:200px; height:100%;
            background:radial-gradient(ellipse at right,rgba(236,72,153,0.08),transparent 70%);
            pointer-events:none;
        "></div>
        <div style="display:flex; align-items:center; gap:10px; margin-bottom:10px;">
            <div style="
                width:28px; height:28px; border-radius:8px;
                background:linear-gradient(135deg,#7c3aed,#ec4899);
                display:flex; align-items:center; justify-content:center;
                font-size:14px; flex-shrink:0;
                box-shadow:0 4px 12px rgba(124,58,237,0.4);
            ">🤖</div>
            <div>
                <span style="font-size:0.7rem; font-weight:700; color:#a78bfa; letter-spacing:0.1em; text-transform:uppercase;">
                    ProAct Agent · Live Intervention
                </span>
                <span style="
                    margin-left:10px; font-size:0.65rem; padding:2px 8px;
                    background:rgba(34,197,94,0.15); color:#4ade80;
                    border:1px solid rgba(34,197,94,0.25); border-radius:20px;
                ">● ACTIVE</span>
            </div>
        </div>
        <div style="color:#ddd6fe; font-size:0.93rem; line-height:1.7; white-space:pre-wrap;">{message}</div>
    </div>
    """), unsafe_allow_html=True)


# ──────────────────────────────────────────────────────────────────────────────
# AGENT CONTENT CARD (micro-steps / smart content)
# ──────────────────────────────────────────────────────────────────────────────

def render_agent_content(title: str, icon: str, content: str, color: str = "#8b5cf6"):
    st.markdown(textwrap.dedent(f"""
    <div class="proact-animate" style="
        background: rgba(255,255,255,0.02);
        border: 1px solid {color}30;
        border-radius: 14px;
        padding: 20px;
        margin-top: 12px;
    ">
        <div style="display:flex; align-items:center; gap:8px; margin-bottom:14px;">
            <span style="font-size:18px;">{icon}</span>
            <span style="font-size:0.78rem; font-weight:700; color:{color};
                         letter-spacing:0.08em; text-transform:uppercase;">{title}</span>
        </div>
        <div style="color:#cbd5e1; font-size:0.88rem; line-height:1.75; white-space:pre-wrap;">{content}</div>
    </div>
    """), unsafe_allow_html=True)


# ──────────────────────────────────────────────────────────────────────────────
# EMPTY STATE
# ──────────────────────────────────────────────────────────────────────────────

def render_empty_state():
    st.markdown(textwrap.dedent("""
    <div style="
        text-align:center; padding:80px 20px;
        background:rgba(255,255,255,0.015);
        border:1px dashed rgba(124,58,237,0.2);
        border-radius:20px; margin-top:20px;
    ">
        <div style="font-size:3.5rem; margin-bottom:16px;">🎯</div>
        <div style="font-size:1.2rem; font-weight:700; color:#475569; margin-bottom:8px;">
            No active tasks
        </div>
        <div style="font-size:0.88rem; color:#334155; max-width:340px; margin:0 auto; line-height:1.6;">
            Add your first task from the sidebar. ProAct will immediately score its urgency
            and the agent will start preparing resources for you.
        </div>
    </div>
    """), unsafe_allow_html=True)


# ──────────────────────────────────────────────────────────────────────────────
# SECTION TITLE
# ──────────────────────────────────────────────────────────────────────────────

def section_title(icon: str, text: str, subtitle: str = ""):
    sub = f'<div style="color:#475569; font-size:0.8rem; margin-top:2px;">{subtitle}</div>' if subtitle else ""
    st.markdown(textwrap.dedent(f"""
    <div style="display:flex; align-items:center; gap:10px; margin-bottom:18px;">
        <span style="font-size:1.1rem;">{icon}</span>
        <div>
            <div style="font-size:1.05rem; font-weight:700; color:#e2e8f0;">{text}</div>
            {sub}
        </div>
    </div>
    """), unsafe_allow_html=True)

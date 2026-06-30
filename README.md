# ProAct — Last-Minute Life Saver ⚡

> Hackathon project for **Vibe 2 Ship** · Theme: *The Last-Minute Life Saver*

ProAct is an **agentic productivity companion** built with Streamlit + LangChain + Gemini. It doesn't just list your tasks — it **autonomously prioritises them by urgency** and **proactively generates actionable micro-steps** before you even ask.

---

## 🚀 Quick Start

### 1. Install dependencies
```bash
pip install -r requirements.txt
```

### 2. Set up your Gemini API Key
Copy `.env.example` to `.env` and add your key:
```bash
cp .env.example .env
# Edit .env and set GOOGLE_API_KEY=your_key_here
```
Or simply paste your API key directly in the sidebar of the app.

### 3. Run the app
```bash
streamlit run app.py
```

---

## 🗂️ Project Structure

```
ProAct-LifeSaver/
├── app.py                  # Main Streamlit dashboard (entry point)
├── requirements.txt
├── .env.example
└── app/
    ├── __init__.py
    ├── engine.py           # Rule engine — urgency score calculation
    ├── agent.py            # LangChain + Gemini agentic core
    └── ui_components.py    # Reusable Streamlit UI components
```

---

## 🧠 How it Works

| Component | Role |
|-----------|------|
| **Rule Engine** (`engine.py`) | Calculates urgency score = `(1 / hours_left) × complexity × 24`. Overdue tasks get score ≥ 999. |
| **Agent** (`agent.py`) | Uses `gemini-1.5-flash` via LangChain to generate 4 micro-steps per task, task summaries, and a live intervention message. |
| **Dashboard** (`app.py`) | Streamlit UI with sidebar task form, colour-coded task cards, agent intervention banner, and per-task micro-step panel. |

---

## ☁️ Deploy to Google Cloud Run (optional)

If deploying to Cloud Run, set `GOOGLE_API_KEY` as a secret and run:
```bash
gcloud run deploy proact \
  --source . \
  --port 8501 \
  --set-env-vars GOOGLE_API_KEY=your_key \
  --allow-unauthenticated
```

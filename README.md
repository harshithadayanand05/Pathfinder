# 🧭 PathFinder — Discover your domain, then follow the roadmap

Many students choose a domain (SDE, Cloud, Data, Cybersecurity...) without ever trying it.
**PathFinder** lets students *try before they choose*: an interest quiz plus small real tasks from
each domain, then it recommends the best-matching domains, gives a roadmap, an AI mentor,
and keeps them going with streaks and badges. Built for **all streams**, not only engineering.

## ✨ Features
- 🔐 **Login & sign-up**: passwords stored only as salted PBKDF2 hashes
- 🔍 **Discovery test**: 7-question interest quiz + **22 hands-on mini tasks** across **11 domains**
  (Quick mode: 1 task per domain, Full mode: 2 per domain; answer options are shuffled)
- ⭐ **Enjoyment rating** for each task, so enjoyment counts as much as getting it right
- 🎯 **Top 3 matches** with reasons, "a day in this job", and a **radar chart** of all domains
- 🗺️ **Roadmaps** with free resources, key skills and a progress tracker
- 💬 **AI Career Mentor** (Google Gemini) that knows the student's top matches
- 🔥 **Daily streaks** and 🏅 **9 achievement badges**
- 🏠 **Dashboard** with stats and quick next steps

**Domains:** SDE · AI/ML · Data Analytics · Cloud & DevOps · Cybersecurity · Mobile Apps ·
UI/UX Design · Software Testing · Business/Product Analyst · Digital Marketing · Finance & Accounting

## How matching works
`score = 40% interest quiz + 30% tasks correct + 30% enjoyment` — see `src/scoring.py`.

## Tech stack
Python · Streamlit · SQLite · Plotly · Google Gemini API (google-genai)

## Project structure
```
pathfinder/
├── app.py                  # Streamlit app: login + all pages
├── data/
│   ├── domains.json        # 11 domains: description, skills, roadmap
│   └── questions.json      # interest quiz + 22 mini tasks
├── src/
│   ├── auth.py             # sign-up / login with hashed passwords
│   ├── chatbot.py          # AI mentor (Gemini)
│   ├── data_loader.py      # reads the JSON files
│   ├── gamification.py     # streaks and badges
│   ├── scoring.py          # match % calculation
│   ├── storage.py          # SQLite: users, results, progress, activity
│   └── ui.py               # styling, cards, radar chart
├── .streamlit/
│   ├── config.toml         # theme
│   └── secrets.toml.example
└── requirements.txt
```

## Run it locally
```bash
python -m venv venv
# Windows: venv\Scripts\activate      Mac/Linux: source venv/bin/activate
pip install -r requirements.txt
streamlit run app.py
```

### Turn on the AI mentor (optional, free)
1. Get a free key at https://aistudio.google.com/apikey
2. Copy `.streamlit/secrets.toml.example` to `.streamlit/secrets.toml` and paste your key.
3. Restart the app. On Streamlit Cloud, paste the same line in **App settings → Secrets**.

`secrets.toml` is in `.gitignore`, so your key never goes to GitHub.

## Add a new domain
1. Add it to `data/domains.json`
2. Add 2 mini tasks for it in `data/questions.json` → `tasks`
3. Add its id to a few quiz options' `domains`

## Planned
- [ ] Cloud database (Firebase / Supabase) so data survives redeploys
- [ ] Salary ranges and companies hiring per domain
- [ ] College admin dashboard
- [ ] Hindi / regional language support

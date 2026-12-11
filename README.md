# 🧭 PathFinder — Discover your domain, then follow the roadmap

Many students choose a domain (SDE, Cloud, Data Science, Cybersecurity...) without ever trying it.
**PathFinder** lets students *try before they choose*: a short interest quiz plus small real tasks from
each domain, then it recommends the best-matching domains and gives a step-by-step roadmap with free resources.

## Features (Version 1)
- 🔍 **Interest quiz** — 5 quick questions about what you enjoy
- 🧪 **Mini hands-on tasks** — one real task per domain (fix a bug, spot a phishing email, pick a design...)
- ⭐ **Enjoyment rating** — rate each task; enjoyment counts as much as getting it right
- 🎯 **Top 3 matches** with match % and reasons
- 🗺️ **Roadmaps** with free resources for 6 domains (including one non-engineering domain)
- 📈 **Progress tracker** saved in SQLite

## How matching works
`score = 40% interest quiz + 30% task correct + 30% enjoyment` — see `src/scoring.py`.

## Tech stack
Python · Streamlit · SQLite · pandas · JSON data files

## Project structure
```
pathfinder/
├── app.py               # Streamlit app (all pages)
├── data/
│   ├── domains.json     # domains, descriptions, roadmaps
│   └── questions.json   # quiz questions + mini tasks
├── src/
│   ├── data_loader.py   # reads the JSON files
│   ├── scoring.py       # match % calculation
│   └── storage.py       # SQLite: results + progress
├── requirements.txt
└── README.md
```

## Run it locally
```bash
python -m venv venv
# Windows: venv\Scripts\activate      Mac/Linux: source venv/bin/activate
pip install -r requirements.txt
streamlit run app.py
```

## Add a new domain
1. Add it to `data/domains.json` (name, icon, about, day_in_life, roadmap)
2. Add a mini task for it in `data/questions.json` → `tasks`
3. Add its id to a few quiz options' `domains` so the quiz can point to it

## Roadmap (planned)
- [ ] AI career chatbot
- [ ] Salary ranges and companies hiring per domain
- [ ] Streaks and badges
- [ ] Login with Firebase / Google
- [ ] College admin dashboard
- [ ] Streams beyond engineering (commerce, arts, medical)

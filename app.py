"""PathFinder: helps students discover which domain suits them and follow a roadmap.

Run with:  streamlit run app.py
"""
import html
import random
import hashlib
import time
from datetime import date, timedelta

import pandas as pd
import streamlit as st

from src import auth, chatbot, gamification, planner, sharecard, storage, ui
from src.data_loader import load_domains, load_questions
from src.scoring import calculate_scores, top_matches

st.set_page_config(page_title="PathFinder", page_icon="🧭", layout="wide")
storage.init_db()
ui.inject_css()
DOMAINS = load_domains()
QUESTIONS = load_questions()
STREAMS = ["Engineering", "Science", "Commerce", "Arts / Humanities", "Other"]

DASH, DISC, RES, EXPL = "🏠 Dashboard", "🔍 Discover", "🎯 My Results", "🧰 Explore & Compare"
ROAD, MENTOR, INTV, CV = "🗺️ Roadmaps", "💬 AI Mentor", "🎤 Interview Practice", "📄 Resume Check"
ACH, LB, ADMIN = "🏅 Achievements", "🏆 Leaderboard", "📊 College Insights"

ss = st.session_state
ss.setdefault("user", None)
ss.setdefault("chat", [])
ss.setdefault("seed", random.randint(0, 10**6))
ss.setdefault("nav", DASH)
ss.setdefault("roadmap_domain", list(DOMAINS)[0])


def secrets():
    try:
        return dict(st.secrets)
    except Exception:
        return {}


def short(d_id):
    return DOMAINS[d_id]["name"].split(" (")[0]


def go_to(page, domain=None):
    ss.nav = page
    if domain:
        ss.roadmap_domain = domain


def is_admin(user):
    admins = secrets().get("ADMIN_USERS", "")
    if isinstance(admins, str):
        admins = [a.strip().lower() for a in admins.split(",")]
    return user["username"] in admins


def ai_or_warning():
    """Returns (key, model) or shows setup help and returns (None, None)."""
    key, model = chatbot.get_settings(secrets())
    if not key:
        st.warning("This AI feature needs a free Gemini API key.")
        st.markdown(
            "1. Get a free key at **https://aistudio.google.com/apikey**\n"
            "2. Create `.streamlit/secrets.toml` in the project folder with:\n"
            "```toml\nGEMINI_API_KEY = \"paste-your-key-here\"\nGEMINI_MODEL = \"gemini-3.8-flash\"\n```\n"
            "3. Restart the app. (On Streamlit Cloud: app **Settings → Secrets**.)")
    return key, model


def show_stream(pieces, waiting="Thinking..."):
    """Shows an AI answer word by word as it arrives. Returns the full text, or None on error."""
    start = time.time()
    note = st.empty()
    note.caption(f"⏳ {waiting}")

    def watched():
        first = True
        for piece in pieces:
            if first:
                note.empty()
                first = False
            yield piece

    try:
        text = st.write_stream(watched())
    except Exception as e:
        note.empty()
        st.error(chatbot.friendly_error(e))
        return None
    note.caption(f"⚡ Answered in {time.time() - start:.1f} s")
    return text if isinstance(text, str) else "".join(map(str, text))


def user_top(user, n=3):
    results = storage.latest_result(user["username"]) or {}
    return results, (top_matches(results, n) if results else [])


# ======================= Login / Sign up =======================
def auth_page():
    ui.hero("🧭 PathFinder", "Not sure which domain is right for you? Try it before you choose.", big=True)
    left, right = st.columns([1.1, 1])
    with left:
        st.markdown("### How it works")
        st.markdown(
            "1. **Take a 10-minute test**: an interest quiz plus real mini tasks from each domain\n"
            "2. **See your top matches** with reasons, a radar chart and a shareable card\n"
            "3. **Compare domains** and follow a roadmap with a personal study plan\n"
            "4. **Practise with AI**: career mentor, mock interviews and resume checks\n"
            "5. **Stay motivated** with streaks, badges, goals and a leaderboard")
        st.markdown(f"**{len(DOMAINS)} domains** · **{len(QUESTIONS['tasks'])} mini tasks** · "
                    "engineering and non-engineering")
    with right:
        tab_login, tab_signup = st.tabs(["Log in", "Sign up"])
        with tab_login, st.form("login"):
            u = st.text_input("Username")
            p = st.text_input("Password", type="password")
            if st.form_submit_button("Log in", type="primary", width="stretch"):
                user = auth.login(u, p)
                if user:
                    ss.user = user
                    storage.log_activity(user["username"], "login")
                    st.rerun()
                else:
                    st.error("Wrong username or password.")
        with tab_signup, st.form("signup"):
            name = st.text_input("Your name")
            u = st.text_input("Choose a username", help="3-20 characters: letters, numbers or _")
            stream = st.selectbox("Your stream", STREAMS)
            college = st.text_input("College (optional)", help="Used for your college leaderboard")
            p = st.text_input("Password (min 6 characters)", type="password")
            if st.form_submit_button("Create account", type="primary", width="stretch"):
                ok, msg = auth.sign_up(u, name, stream, p, college)
                (st.success if ok else st.error)(msg + (" Now log in." if ok else ""))


# ======================= Dashboard =======================
def dashboard(user):
    uname = user["username"]
    ui.hero(f"Hi {user['display_name']} 👋", "Small steps every day add up. Here's where you are.")
    days = storage.active_days(uname)
    done = storage.all_done_steps(uname)
    blist = gamification.badges(uname, DOMAINS)
    results, top = user_top(user, 1)
    best = top[0] if top else None

    c = st.columns(4)
    ui.stat(c[0], f"🔥 {gamification.current_streak(days)}", "day streak")
    ui.stat(c[1], sum(len(s) for s in done.values()), "roadmap steps done")
    ui.stat(c[2], f"{sum(b['earned'] for b in blist)}/{len(blist)}", "badges earned")
    ui.stat(c[3], f"⭐ {gamification.points(uname, DOMAINS)}", "points")

    goal = storage.get_goal(uname)
    if goal:
        left = (goal["target_date"] - date.today()).days
        d = DOMAINS.get(goal["domain"])
        pct = len(done.get(goal["domain"], set())) / len(d["roadmap"]) if d else 0
        st.markdown(f'<div class="card"><h3>🎯 My goal: {html.escape(goal["text"])}</h3>'
                    f'<div class="muted">{"⏳ " + str(left) + " days left" if left >= 0 else "⌛ Deadline passed: set a new date"}'
                    f'{" · " + d["icon"] + " " + short(goal["domain"]) + f" roadmap {pct:.0%} done" if d else ""}</div></div>',
                    unsafe_allow_html=True)

    st.markdown("### What next?")
    a, b, c3 = st.columns(3)
    if not best:
        a.button("🔍 Take the discovery test", on_click=go_to, args=(DISC,), width="stretch", type="primary")
    else:
        a.button(f"🗺️ Continue {short(best)} roadmap", on_click=go_to, args=(ROAD, best),
                 width="stretch", type="primary")
    b.button("🎤 Practise an interview", on_click=go_to, args=(INTV,), width="stretch")
    c3.button("📄 Check my resume", on_click=go_to, args=(CV,), width="stretch")

    st.markdown("### Explore domains")
    cols = st.columns(2)
    for i, d in enumerate(DOMAINS.values()):
        with cols[i % 2]:
            ui.domain_card(d)


# ======================= Discover =======================
def shuffled(task_index, options):
    """Shuffle answer options the same way on every rerun (so the right answer isn't always first)."""
    order = list(range(len(options)))
    random.Random(ss.seed * 1000 + task_index).shuffle(order)
    return order


def discover(user):
    ui.hero("🔍 Discover your domain", "Answer honestly. Enjoyment matters as much as getting it right.")
    mode = st.radio("Test length", ["Quick (1 task per domain, ~8 min)", "Full (2 tasks per domain, ~15 min)"],
                    horizontal=True)
    tasks = list(enumerate(QUESTIONS["tasks"]))
    if mode.startswith("Quick"):
        picked = {}
        for i, t in tasks:
            picked.setdefault(t["domain"], []).append((i, t))
        rng = random.Random(ss.seed)
        tasks = [rng.choice(v) for v in picked.values()]

    with st.form("discover_form"):
        st.subheader("Part 1 · Interest quiz")
        interest_answers = []
        for qi, q in enumerate(QUESTIONS["interest_questions"]):
            texts = [o["text"] for o in q["options"]]
            choice = st.radio(f"**{qi + 1}. {q['question']}**", texts, index=None, key=f"q{qi}")
            interest_answers.append(texts.index(choice) if choice else None)

        st.subheader("Part 2 · Try real mini tasks")
        chosen = {}
        for n, (i, t) in enumerate(tasks, start=1):
            with st.container(border=True):
                st.markdown(f"**Task {n} · {t['title']}**")
                st.markdown(t["prompt"])
                order = shuffled(i, t["options"])
                display = [t["options"][k] for k in order]
                pick = st.radio("Your answer", display, index=None, key=f"t{i}")
                rating = st.select_slider("How much did you enjoy this task?", options=[1, 2, 3, 4, 5], value=3,
                                          format_func=lambda v: ["😴", "🙁", "😐", "🙂", "🤩"][v - 1], key=f"e{i}")
                chosen[i] = (order[display.index(pick)] if pick else None, rating)

        submitted = st.form_submit_button("See my results 🚀", type="primary", width="stretch")

    if submitted:
        if None in interest_answers:
            st.warning("Please answer all the quiz questions in Part 1.")
            return
        task_results, enjoyment = {}, {}
        for i, t in tasks:
            ans, rating = chosen[i]
            task_results.setdefault(t["domain"], []).append(ans == t["answer"])
            enjoyment.setdefault(t["domain"], []).append(rating)
        results = calculate_scores(QUESTIONS, interest_answers, task_results, enjoyment, list(DOMAINS))
        storage.save_result(user["username"], results)
        storage.log_activity(user["username"], "test")
        st.balloons()
        st.success("Done! Your results are ready.")
        st.button("🎯 See my results", on_click=go_to, args=(RES,), type="primary")
        with st.expander("Task answers explained"):
            for i, t in tasks:
                ok = chosen[i][0] == t["answer"]
                st.write(f"{'✅' if ok else '❌'} **{t['title']}**: {t['explain']}")


# ======================= Results =======================
def my_results(user):
    ui.hero("🎯 Your best matches", "Based on your interests, your task performance and what you enjoyed.")
    results, top = user_top(user)
    if not results:
        st.info("No results yet. Take the discovery test first.")
        st.button("🔍 Take the test", on_click=go_to, args=(DISC,), type="primary")
        return
    left, right = st.columns([1.1, 1])
    with left:
        for rank, d_id in enumerate(top, start=1):
            ui.match_card(rank, DOMAINS[d_id], results[d_id]["score"], results[d_id]["reasons"])
            st.button(f"Start the {short(d_id)} roadmap →", key=f"go_{d_id}", on_click=go_to, args=(ROAD, d_id))
    with right:
        st.markdown("#### Your match across all domains")
        st.plotly_chart(ui.radar_chart(DOMAINS, results), width="stretch")
        st.caption("Score = 40% interest quiz + 30% tasks correct + 30% enjoyment.")

        st.markdown("#### 📤 Share your result")
        card = sharecard.make_card(user["display_name"],
                                   [(short(d), results[d]["score"], DOMAINS[d]["color"]) for d in top])
        st.image(card, width=260)
        st.download_button("⬇️ Download result card (PNG)", card, file_name="my_pathfinder_result.png",
                           mime="image/png", width="stretch")

    st.markdown("### 🚫 Probably not for you (for now)")
    st.caption("Your lowest matches. Skipping these saves you time; you can always retake the test later.")
    bottom = sorted(results, key=lambda d: results[d]["score"])[:3]
    cols = st.columns(3)
    for col, d_id in zip(cols, bottom):
        col.markdown(f'<div class="card"><h3>{DOMAINS[d_id]["icon"]} {short(d_id)}</h3>'
                     f'<div class="muted">{results[d_id]["score"]:.0f}% match</div></div>', unsafe_allow_html=True)

    history = storage.result_history(user["username"])
    st.markdown("### 📈 How your matches changed")
    if len(history) < 2:
        st.info("Retake the test after a few weeks of learning to see how your interests change.")
    else:
        latest_top = top_matches(history[-1][1])
        df = pd.DataFrame([{short(d): s[d]["score"] for d in latest_top} for _, s in history],
                          index=[f"Test {i} ({c[:10]})" for i, (c, _) in enumerate(history, start=1)])
        st.line_chart(df)
    st.button("🔁 Retake the test", on_click=go_to, args=(DISC,))


# ======================= Explore & Compare =======================
def explore(user):
    ui.hero("🧰 Explore & Compare", "See how domains differ before you commit.")
    ids = list(DOMAINS)
    _, top = user_top(user)
    picked = st.multiselect("Pick 2-4 domains to compare", ids, default=top or ids[:3], max_selections=4,
                            format_func=lambda k: f"{DOMAINS[k]['icon']} {short(k)}")
    if not picked:
        return
    st.plotly_chart(ui.compare_chart(DOMAINS, picked), width="stretch")

    rows = {short(d): {
        "Coding needed": "●" * DOMAINS[d]["levels"]["coding"],
        "Math needed": "●" * DOMAINS[d]["levels"]["math"],
        "Creativity": "●" * DOMAINS[d]["levels"]["creativity"],
        "People skills": "●" * DOMAINS[d]["levels"]["people"],
        "Roadmap length": f"~{sum(s.get('hours', 20) for s in DOMAINS[d]['roadmap'])} hours",
        "Open to": DOMAINS[d]["category"],
        "Key skills": ", ".join(DOMAINS[d]["skills"]),
    } for d in picked}
    st.dataframe(pd.DataFrame(rows), width="stretch")

    st.markdown("### Projects and certifications")
    tabs = st.tabs([f"{DOMAINS[d]['icon']} {short(d)}" for d in picked])
    for tab, d in zip(tabs, picked):
        with tab:
            ui.projects_and_certs(DOMAINS[d])


# ======================= Roadmaps =======================
def roadmaps(user):
    uname = user["username"]
    ids = list(DOMAINS)
    d_id = st.selectbox("Choose a domain", ids, index=ids.index(ss.roadmap_domain),
                        format_func=lambda k: f"{DOMAINS[k]['icon']} {DOMAINS[k]['name']}")
    ss.roadmap_domain = d_id
    d = DOMAINS[d_id]
    ui.hero(f"{d['icon']} {d['name']} roadmap", d["about"])
    st.markdown(f"**Key skills:** {ui.chips(d['skills'])}", unsafe_allow_html=True)

    done = storage.done_steps(uname, d_id)
    steps = d["roadmap"]
    st.progress(len(done) / len(steps), text=f"{len(done)} of {len(steps)} steps done")
    if len(done) == len(steps):
        st.success("🏆 You finished this roadmap! Time to build projects and apply.")

    tab_steps, tab_plan, tab_goal, tab_proj = st.tabs(["✅ Steps", "📅 Study planner", "🎯 My goal", "🛠️ Projects & certs"])
    with tab_steps:
        for i, s in enumerate(steps):
            with st.container(border=True):
                c1, c2 = st.columns([5, 1])
                checked = c1.checkbox(f"**Step {i + 1}:** {s['step']}  ·  _~{s.get('hours', 20)} h_",
                                      value=i in done, key=f"{d_id}_{i}")
                c2.link_button("📚 Learn", s["resource"], width="stretch")
                if checked != (i in done):
                    storage.set_step(uname, d_id, i, checked)
                    if checked:
                        storage.log_activity(uname, "step")
                    st.rerun()

    with tab_plan:
        st.markdown("Tell us how much time you have, and we'll plan the rest of this roadmap.")
        a, b = st.columns(2)
        hpd = a.slider("Hours per day", 0.5, 6.0, 2.0, 0.5)
        dpw = b.slider("Days per week", 1, 7, 6)
        rows, finish = planner.make_plan(steps, done, hpd, dpw)
        if not rows:
            st.success("Nothing left to plan. You've done every step!")
        else:
            st.markdown(f"#### 🏁 You can finish by **{finish.strftime('%d %B %Y')}**  "
                        f"({(finish - date.today()).days} days)")
            st.dataframe(pd.DataFrame(rows), hide_index=True, width="stretch")
            goal = storage.get_goal(uname)
            if goal and goal["domain"] == d_id and finish > goal["target_date"]:
                st.warning(f"At this pace you'll miss your goal date ({goal['target_date']:%d %b %Y}). "
                           "Try a few more hours per week.")

    with tab_goal:
        goal = storage.get_goal(uname)
        if goal:
            st.info(f"Current goal: **{goal['text']}** by **{goal['target_date']:%d %b %Y}**")
        with st.form("goal"):
            text = st.text_input("Your goal", value=goal["text"] if goal else f"Get a {short(d_id)} internship")
            target = st.date_input("Target date", value=goal["target_date"] if goal else date.today() + timedelta(days=180),
                                   min_value=date.today())
            if st.form_submit_button("Save goal", type="primary"):
                storage.set_goal(uname, text.strip() or "My goal", d_id, target)
                storage.log_activity(uname, "goal")
                st.success("Goal saved! You'll see it on your dashboard.")
        if goal and st.button("Remove goal"):
            storage.clear_goal(uname)
            st.rerun()

    with tab_proj:
        ui.projects_and_certs(d)


# ======================= AI Mentor =======================
def ai_mentor(user):
    ui.hero("💬 AI Career Mentor", "Ask anything about domains, skills, projects or placements.")
    key, model = ai_or_warning()
    if not key:
        return
    results, top = user_top(user)
    system = chatbot.build_system_prompt(user["display_name"], user.get("stream"),
                                         [(DOMAINS[d]["name"], results[d]["score"]) for d in top])
    if not ss.chat:
        st.markdown("**Try asking:**")
        cols = st.columns(3)
        samples = ["Which domain suits me best and why?",
                   "Give me a 3-month plan for my top domain",
                   "What projects should I build for placements?"]
        for c, q in zip(cols, samples):
            if c.button(q, width="stretch"):
                ss.pending_question = q
                st.rerun()

    for m in ss.chat:
        with st.chat_message(m["role"], avatar="🧑‍🎓" if m["role"] == "user" else "🧭"):
            st.markdown(m["content"])

    question = st.chat_input("Type your question...") or ss.pop("pending_question", None)
    if question:
        with st.chat_message("user", avatar="🧑‍🎓"):
            st.markdown(question)
        with st.chat_message("assistant", avatar="🧭"):
            answer = show_stream(chatbot.ask_stream(key, model, system, ss.chat, question))
        if answer is None:
            return
        ss.chat += [{"role": "user", "content": question}, {"role": "assistant", "content": answer}]
        storage.log_activity(user["username"], "chat")

    if ss.chat and st.button("🗑️ Clear chat"):
        ss.chat = []
        st.rerun()


# ======================= Interview Practice =======================
def interview(user):
    ui.hero("🎤 Interview Practice", "Answer real interview questions and get instant AI feedback.")
    key, model = ai_or_warning()
    if not key:
        return
    _, top = user_top(user)
    ids = list(DOMAINS)
    a, b = st.columns(2)
    d_id = a.selectbox("Domain", ids, index=ids.index(top[0]) if top else 0,
                       format_func=lambda k: f"{DOMAINS[k]['icon']} {short(k)}")
    level = b.radio("Level", ["Easy", "Medium", "Hard"], horizontal=True)
    ss.setdefault("iv", {"asked": [], "question": None, "feedback": None, "domain": None})
    iv = ss.iv

    if st.button("🎲 New question", type="primary"):
        with st.spinner("Picking a question..."):
            try:
                q = chatbot.interview_question(key, model, DOMAINS[d_id]["name"], level, iv["asked"][-8:])
            except Exception as e:
                st.error(chatbot.friendly_error(e))
                return
        ss.iv = iv = {"asked": iv["asked"] + [q], "question": q, "feedback": None, "domain": d_id}
        ss.pop("iv_answer", None)

    if not iv["question"]:
        st.info("Click **New question** to start. Tip: answer as you would speak in a real interview.")
        return
    with st.container(border=True):
        st.markdown(f"#### ❓ {iv['question']}")
    answer = st.text_area("Your answer", key="iv_answer", height=160)
    if st.button("✅ Get feedback", disabled=not answer.strip()):
        with st.container(border=True):
            feedback = show_stream(chatbot.grade_answer_stream(key, model, DOMAINS[iv["domain"] or d_id]["name"],
                                                               iv["question"], answer), "Reviewing your answer...")
        if feedback is None:
            return
        iv["feedback"] = feedback
        storage.log_activity(user["username"], "interview")
    elif iv["feedback"]:
        with st.container(border=True):
            st.markdown(iv["feedback"])
    st.caption(f"Questions practised this session: {len(iv['asked'])}")


# ======================= Resume Check =======================
def resume_check(user):
    ui.hero("📄 Resume Check", "Upload your resume and see how well it fits your chosen domain.")
    key, model = ai_or_warning()
    if not key:
        return
    _, top = user_top(user)
    ids = list(DOMAINS)
    d_id = st.selectbox("Target domain", ids, index=ids.index(top[0]) if top else 0,
                        format_func=lambda k: f"{DOMAINS[k]['icon']} {DOMAINS[k]['name']}")
    file = st.file_uploader("Upload your resume (PDF)", type=["pdf"])
    st.caption("Your resume is only sent to the AI for this review. It is not saved.")
    if file and st.button("🔎 Review my resume", type="primary"):
        try:
            from pypdf import PdfReader
            text = "\n".join((p.extract_text() or "") for p in PdfReader(file).pages)
        except Exception as e:
            st.error(f"Couldn't read the PDF: {e}")
            return
        if len(text.strip()) < 100:
            st.error("Couldn't find enough text in this PDF. If it's a scanned image, export it from Word/Canva as a text PDF.")
            return
        cache_key = hashlib.sha256((d_id + text).encode()).hexdigest()
        cache = ss.setdefault("resume_cache", {})
        if cache_key in cache:  # same resume + same domain: show the earlier review instantly
            ss.last_review = cache[cache_key]
            st.caption("⚡ Same resume as before, so here's your earlier review.")
        else:
            with st.container(border=True):
                review = show_stream(chatbot.review_resume_stream(key, model, DOMAINS[d_id]["name"], text),
                                     "Reading your resume...")
            if review is None:
                return
            cache[cache_key] = ss.last_review = review
            storage.log_activity(user["username"], "resume")
            return
    if ss.get("last_review"):
        with st.container(border=True):
            st.markdown(ss.last_review)


# ======================= Achievements =======================
def achievements(user):
    uname = user["username"]
    ui.hero("🏅 Achievements", "Keep your streak alive by being active every day.")
    days = storage.active_days(uname)
    c = st.columns(4)
    ui.stat(c[0], f"🔥 {gamification.current_streak(days)}", "current streak")
    ui.stat(c[1], f"⭐ {gamification.longest_streak(days)}", "longest streak")
    ui.stat(c[2], f"📅 {len(days)}", "active days")
    ui.stat(c[3], f"🏆 {gamification.points(uname, DOMAINS)}", "points")

    st.markdown("### Badges")
    blist = gamification.badges(uname, DOMAINS)
    for row in range(0, len(blist), 3):
        cols = st.columns(3)
        for col, b in zip(cols, blist[row:row + 3]):
            ui.badge_tile(col, b)

    st.markdown("### Roadmap progress")
    done = storage.all_done_steps(uname)
    if not done:
        st.info("No roadmap steps ticked yet.")
    shown = [d for d in done if d in DOMAINS]
    for row in range(0, len(shown), 3):
        cols = st.columns(3)
        for col, d_id in zip(cols, shown[row:row + 3]):
            d = DOMAINS[d_id]
            pct = len(done[d_id]) / len(d["roadmap"])
            col.markdown(f'<div class="card" style="display:flex;gap:1rem;align-items:center">{ui.ring_progress(pct, d["color"])}'
                         f'<div><h3>{d["icon"]} {html.escape(short(d_id))}</h3><div class="muted">'
                         f'{len(done[d_id])} of {len(d["roadmap"])} steps</div></div></div>', unsafe_allow_html=True)
    st.caption("Points: 10 per roadmap step · 20 per test (up to 3) · 5 per active day · 15 per badge")


# ======================= Leaderboard =======================
def leaderboard(user):
    ui.hero("🏆 Leaderboard", "Learn every day, climb the board.")
    users = storage.all_users()
    mine = (user.get("college") or "").strip().lower()
    scope = st.radio("Show", ["Everyone", "My college"], horizontal=True, disabled=not mine,
                     help=None if mine else "Add your college when signing up to see a college board.")
    if scope == "My college":
        users = [u for u in users if (u.get("college") or "").strip().lower() == mine]
    rows = []
    for u in users:
        _, t = user_top(u, 1)
        rows.append({"Name": u["display_name"].split()[0], "College": u.get("college") or "-",
                     "Top domain": short(t[0]) if t else "-",
                     "Streak 🔥": gamification.current_streak(storage.active_days(u["username"])),
                     "Points ⭐": gamification.points(u["username"], DOMAINS),
                     "_me": u["username"] == user["username"]})
    rows.sort(key=lambda r: r["Points ⭐"], reverse=True)
    for i, r in enumerate(rows, start=1):
        r["Rank"] = {1: "🥇", 2: "🥈", 3: "🥉"}.get(i, str(i))
        if r["_me"]:
            st.success(f"You are #{i} of {len(rows)} with {r['Points ⭐']} points.")
    df = pd.DataFrame(rows[:50]).drop(columns="_me")
    st.dataframe(df[["Rank", "Name", "College", "Top domain", "Streak 🔥", "Points ⭐"]],
                 hide_index=True, width="stretch")


# ======================= College Insights (admin) =======================
def college_insights(user):
    ui.hero("📊 College Insights", "For placement officers: what domains are students choosing?")
    users = storage.all_users()
    colleges = sorted({u["college"] for u in users if u.get("college")})
    pick = st.selectbox("College", ["All colleges"] + colleges)
    if pick != "All colleges":
        users = [u for u in users if u.get("college") == pick]

    rows = []
    for u in users:
        res, t = user_top(u, 1)
        steps = sum(len(s) for s in storage.all_done_steps(u["username"]).values())
        rows.append({"Name": u["display_name"], "Username": u["username"], "Stream": u.get("stream"),
                     "College": u.get("college") or "-", "Took test": bool(res),
                     "Top domain": short(t[0]) if t else "-", "Roadmap steps done": steps,
                     "Active days": len(storage.active_days(u["username"]))})
    df = pd.DataFrame(rows)
    c = st.columns(4)
    ui.stat(c[0], len(df), "students")
    ui.stat(c[1], int(df["Took test"].sum()) if len(df) else 0, "took the test")
    ui.stat(c[2], f"{df['Roadmap steps done'].mean():.1f}" if len(df) else 0, "avg steps done")
    week = sum(1 for u in users if any(d >= date.today() - timedelta(days=7) for d in storage.active_days(u["username"])))
    ui.stat(c[3], week, "active this week")
    if not len(df):
        st.info("No students yet.")
        return
    left, right = st.columns(2)
    with left:
        st.markdown("#### Top-match domains")
        counts = df[df["Top domain"] != "-"]["Top domain"].value_counts()
        st.bar_chart(counts, horizontal=True) if len(counts) else st.info("No tests taken yet.")
    with right:
        st.markdown("#### Students by stream")
        st.bar_chart(df["Stream"].value_counts(), horizontal=True)
    st.markdown("#### All students")
    st.dataframe(df, hide_index=True, width="stretch")
    st.download_button("⬇️ Download as CSV", df.to_csv(index=False), file_name="pathfinder_students.csv",
                       mime="text/csv")


# ======================= Main =======================
if not ss.user:
    auth_page()
else:
    user = ss.user
    pages = {DASH: dashboard, DISC: discover, RES: my_results, EXPL: explore, ROAD: roadmaps,
             MENTOR: ai_mentor, INTV: interview, CV: resume_check, ACH: achievements, LB: leaderboard}
    if is_admin(user):
        pages[ADMIN] = college_insights
    if ss.nav not in pages:
        ss.nav = DASH
    with st.sidebar:
        st.markdown("## 🧭 PathFinder")
        streak = gamification.current_streak(storage.active_days(user['username']))
        st.markdown(f'<div class="side-meta">{html.escape(user["display_name"])}, {html.escape(user.get("stream") or "")}<br>'
                    f'<b>🔥 {streak}-day streak</b> &nbsp; <b>⭐ {gamification.points(user["username"], DOMAINS)} pts</b></div>',
                    unsafe_allow_html=True)
        st.write("")
        st.radio("Go to", list(pages), key="nav", label_visibility="collapsed")
        st.divider()
        if st.button("Log out", width="stretch"):
            for k in ["user", "chat", "iv"]:
                ss.pop(k, None)
            st.rerun()
    pages[ss.nav](user)

"""PathFinder — helps students discover which domain suits them and follow a roadmap.

Run with:  streamlit run app.py
"""
import random

import streamlit as st

from src import auth, chatbot, gamification, storage, ui
from src.data_loader import load_domains, load_questions
from src.scoring import calculate_scores, top_matches

st.set_page_config(page_title="PathFinder", page_icon="🧭", layout="wide")
storage.init_db()
ui.inject_css()
DOMAINS = load_domains()
QUESTIONS = load_questions()
STREAMS = ["Engineering", "Science", "Commerce", "Arts / Humanities", "Other"]
PAGES = ["🏠 Dashboard", "🔍 Discover", "🎯 My Results", "🗺️ Roadmaps", "💬 AI Mentor", "🏅 Achievements"]

ss = st.session_state
ss.setdefault("user", None)
ss.setdefault("chat", [])
ss.setdefault("seed", random.randint(0, 10**6))
ss.setdefault("nav", PAGES[0])
ss.setdefault("roadmap_domain", list(DOMAINS)[0])


def go_to(page, domain=None):
    ss.nav = page
    if domain:
        ss.roadmap_domain = domain


# ======================= Login / Sign up =======================
def auth_page():
    ui.hero("🧭 PathFinder", "Not sure which domain is right for you? Try it before you choose.")
    left, right = st.columns([1.1, 1])
    with left:
        st.markdown("### How it works")
        st.markdown(
            "1. **Take a 10-minute test**: a short interest quiz plus real mini tasks from each domain\n"
            "2. **See your top matches** with reasons and a skill radar\n"
            "3. **Follow a roadmap** with free resources and track your progress\n"
            "4. **Ask the AI mentor** anything about your career\n"
            "5. **Build streaks and earn badges** as you learn")
        st.markdown(f"**{len(DOMAINS)} domains** · **{len(QUESTIONS['tasks'])} mini tasks** · engineering and non-engineering")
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
            p = st.text_input("Password (min 6 characters)", type="password")
            if st.form_submit_button("Create account", type="primary", width="stretch"):
                ok, msg = auth.sign_up(u, name, stream, p)
                (st.success if ok else st.error)(msg + (" Now log in." if ok else ""))


# ======================= Pages =======================
def dashboard(user):
    uname = user["username"]
    ui.hero(f"Hi {user['display_name']} 👋", "Small steps every day add up. Here's where you are.")
    days = storage.active_days(uname)
    done = storage.all_done_steps(uname)
    earned = sum(b["earned"] for b in gamification.badges(uname, DOMAINS))
    result = storage.latest_result(uname)
    best = top_matches(result, 1)[0] if result else None

    c = st.columns(4)
    ui.stat(c[0], f"🔥 {gamification.current_streak(days)}", "day streak")
    ui.stat(c[1], sum(len(s) for s in done.values()), "roadmap steps done")
    ui.stat(c[2], f"{earned}/9", "badges earned")
    ui.stat(c[3], DOMAINS[best]["icon"] if best else "❔", DOMAINS[best]["name"].split(" (")[0] if best else "take the test")

    st.markdown("### What next?")
    a, b, c3 = st.columns(3)
    if not result:
        a.button("🔍 Take the discovery test", on_click=go_to, args=(PAGES[1],), width="stretch", type="primary")
    else:
        a.button(f"🗺️ Continue {DOMAINS[best]['name'].split(' (')[0]} roadmap", on_click=go_to,
                 args=(PAGES[3], best), width="stretch", type="primary")
    b.button("💬 Ask the AI mentor", on_click=go_to, args=(PAGES[4],), width="stretch")
    c3.button("🏅 See my badges", on_click=go_to, args=(PAGES[5],), width="stretch")

    st.markdown("### Explore domains")
    cols = st.columns(2)
    for i, d in enumerate(DOMAINS.values()):
        with cols[i % 2]:
            ui.domain_card(d)


def shuffled(task_index, options):
    """Shuffle answer options the same way on every rerun (so the right answer isn't always first)."""
    order = list(range(len(options)))
    random.Random(ss.seed * 1000 + task_index).shuffle(order)
    return order


def discover(user):
    ui.hero("🔍 Discover your domain", "Answer honestly. Enjoyment matters as much as getting it right.")
    mode = st.radio("Test length", ["Quick (1 task per domain, ~8 min)", "Full (2 tasks per domain, ~15 min)"],
                    horizontal=True)
    quick = mode.startswith("Quick")

    tasks = list(enumerate(QUESTIONS["tasks"]))
    if quick:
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
            d = DOMAINS[t["domain"]]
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
        st.button("🎯 See my results", on_click=go_to, args=(PAGES[2],), type="primary")
        with st.expander("Task answers explained"):
            for i, t in tasks:
                ok = chosen[i][0] == t["answer"]
                st.write(f"{'✅' if ok else '❌'} **{t['title']}**: {t['explain']}")


def my_results(user):
    ui.hero("🎯 Your best matches", "Based on your interests, your task performance and what you enjoyed.")
    results = storage.latest_result(user["username"])
    if not results:
        st.info("No results yet. Take the discovery test first.")
        st.button("🔍 Take the test", on_click=go_to, args=(PAGES[1],), type="primary")
        return
    left, right = st.columns([1.1, 1])
    with left:
        for rank, d_id in enumerate(top_matches(results), start=1):
            ui.match_card(rank, DOMAINS[d_id], results[d_id]["score"], results[d_id]["reasons"])
            st.button(f"Start the {DOMAINS[d_id]['name'].split(' (')[0]} roadmap →", key=f"go_{d_id}",
                      on_click=go_to, args=(PAGES[3], d_id))
    with right:
        st.markdown("#### Your match across all domains")
        st.plotly_chart(ui.radar_chart(DOMAINS, results), width="stretch")
        st.caption("Score = 40% interest quiz + 30% tasks correct + 30% enjoyment.")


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
    for i, s in enumerate(steps):
        with st.container(border=True):
            c1, c2 = st.columns([5, 1])
            checked = c1.checkbox(f"**Step {i + 1}:** {s['step']}", value=i in done, key=f"{d_id}_{i}")
            c2.link_button("📚 Learn", s["resource"], width="stretch")
            if checked != (i in done):
                storage.set_step(uname, d_id, i, checked)
                if checked:
                    storage.log_activity(uname, "step")
                st.rerun()


def ai_mentor(user):
    ui.hero("💬 AI Career Mentor", "Ask anything about domains, skills, projects or placements.")
    try:
        secrets = dict(st.secrets)
    except Exception:
        secrets = {}
    key, model = chatbot.get_settings(secrets)
    if not key:
        st.warning("The AI mentor needs a free Gemini API key.")
        st.markdown(
            "1. Get a free key at **https://aistudio.google.com/apikey**\n"
            "2. Create a file `.streamlit/secrets.toml` in the project folder with:\n"
            "```toml\nGEMINI_API_KEY = \"paste-your-key-here\"\n```\n"
            "3. Restart the app. (On Streamlit Cloud: app **Settings → Secrets**, paste the same line.)")
        return

    results = storage.latest_result(user["username"]) or {}
    top = [(DOMAINS[d]["name"], results[d]["score"]) for d in top_matches(results)] if results else []
    system = chatbot.build_system_prompt(user["display_name"], user.get("stream"), top)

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
        with st.chat_message("assistant", avatar="🧭"), st.spinner("Thinking..."):
            try:
                answer = chatbot.ask(key, model, system, ss.chat, question)
            except Exception as e:
                st.error(f"The AI mentor couldn't answer right now: {e}")
                return
            st.markdown(answer)
        ss.chat += [{"role": "user", "content": question}, {"role": "assistant", "content": answer}]
        storage.log_activity(user["username"], "chat")

    if ss.chat and st.button("🗑️ Clear chat"):
        ss.chat = []
        st.rerun()


def achievements(user):
    uname = user["username"]
    ui.hero("🏅 Achievements", "Keep your streak alive by being active every day.")
    days = storage.active_days(uname)
    c = st.columns(3)
    ui.stat(c[0], f"🔥 {gamification.current_streak(days)}", "current streak (days)")
    ui.stat(c[1], f"⭐ {gamification.longest_streak(days)}", "longest streak")
    ui.stat(c[2], f"📅 {len(days)}", "active days")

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
    for d_id, steps in done.items():
        if d_id in DOMAINS:
            d = DOMAINS[d_id]
            st.progress(len(steps) / len(d["roadmap"]), text=f"{d['icon']} {d['name']}: {len(steps)}/{len(d['roadmap'])}")


# ======================= Main =======================
if not ss.user:
    auth_page()
else:
    user = ss.user
    with st.sidebar:
        st.markdown(f"## 🧭 PathFinder")
        st.markdown(f"**{user['display_name']}** · {user.get('stream') or ''}")
        st.markdown(f"🔥 **{gamification.current_streak(storage.active_days(user['username']))}-day streak**")
        st.radio("Go to", PAGES, key="nav", label_visibility="collapsed")
        st.divider()
        if st.button("Log out", width="stretch"):
            for k in ["user", "chat"]:
                ss.pop(k, None)
            st.rerun()

    {PAGES[0]: dashboard, PAGES[1]: discover, PAGES[2]: my_results, PAGES[3]: roadmaps,
     PAGES[4]: ai_mentor, PAGES[5]: achievements}[ss.nav](user)

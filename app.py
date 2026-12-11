"""PathFinder — helps students discover which domain suits them and follow a roadmap.

Run with:  streamlit run app.py
"""
import pandas as pd
import streamlit as st

from src import storage
from src.data_loader import load_domains, load_questions
from src.scoring import calculate_scores, top_matches

st.set_page_config(page_title="PathFinder", page_icon="🧭", layout="wide")
storage.init_db()
DOMAINS = load_domains()
QUESTIONS = load_questions()

if "username" not in st.session_state:
    st.session_state.username = ""

# ---------------- Sidebar ----------------
st.sidebar.title("🧭 PathFinder")
name = st.sidebar.text_input("Your name", value=st.session_state.username)
st.session_state.username = name.strip().lower()
page = st.sidebar.radio("Go to", ["Home", "Discover", "My Results", "Roadmaps", "My Progress"])


def need_name():
    if not st.session_state.username:
        st.info("👈 Enter your name in the sidebar first, so we can save your results.")
        return True
    return False


# ---------------- Pages ----------------
def home():
    st.title("🧭 PathFinder")
    st.subheader("Not sure which domain is right for you? Try it before you choose.")
    st.write(
        "Most students pick a domain (SDE, Cloud, Data, Cyber...) without ever trying it. "
        "PathFinder gives you a short interest quiz **and small real tasks** from each domain, "
        "then recommends your best matches and a step-by-step roadmap."
    )
    cols = st.columns(3)
    cols[0].metric("Domains", len(DOMAINS))
    cols[1].metric("Mini tasks", len(QUESTIONS["tasks"]))
    cols[2].metric("Time needed", "~10 min")
    st.write("### Domains you can explore")
    for d in DOMAINS.values():
        st.write(f"{d['icon']} **{d['name']}** — {d['about']}")


def discover():
    st.title("🔍 Discover your domain")
    if need_name():
        return

    with st.form("discover_form"):
        st.header("Part 1 · Interest quiz")
        interest_answers = []
        for i, q in enumerate(QUESTIONS["interest_questions"]):
            texts = [o["text"] for o in q["options"]]
            choice = st.radio(f"**{i + 1}. {q['question']}**", texts, index=None, key=f"q{i}")
            interest_answers.append(texts.index(choice) if choice else None)

        st.header("Part 2 · Try real mini tasks")
        st.caption("Answer each task, then rate how much you enjoyed it. Enjoyment matters as much as getting it right!")
        task_answers, enjoyment = {}, {}
        for t in QUESTIONS["tasks"]:
            d = DOMAINS[t["domain"]]
            st.subheader(f"{d['icon']} {t['title']}")
            st.markdown(t["prompt"])
            choice = st.radio("Your answer", t["options"], index=None, key=f"t_{t['domain']}")
            task_answers[t["domain"]] = t["options"].index(choice) if choice else None
            enjoyment[t["domain"]] = st.slider("How much did you enjoy this task?", 1, 5, 3,
                                               key=f"e_{t['domain']}")
            st.divider()

        submitted = st.form_submit_button("See my results 🚀", type="primary")

    if submitted:
        if None in interest_answers:
            st.warning("Please answer all the quiz questions in Part 1.")
            return
        results = calculate_scores(QUESTIONS, interest_answers, task_answers, enjoyment, list(DOMAINS))
        storage.save_result(st.session_state.username, results)
        st.success("Done! Open **My Results** in the sidebar.")
        with st.expander("Task answers explained"):
            for t in QUESTIONS["tasks"]:
                ok = task_answers.get(t["domain"]) == t["answer"]
                st.write(f"{'✅' if ok else '❌'} **{t['title']}** — {t['explain']}")


def my_results():
    st.title("🎯 Your best matches")
    if need_name():
        return
    results = storage.latest_result(st.session_state.username)
    if not results:
        st.info("No results yet. Take the test on the **Discover** page.")
        return

    for rank, d_id in enumerate(top_matches(results), start=1):
        d, r = DOMAINS[d_id], results[d_id]
        st.subheader(f"#{rank}  {d['icon']} {d['name']} — {r['score']:.0f}% match")
        st.progress(min(int(r["score"]), 100))
        for reason in r["reasons"]:
            st.write(f"• {reason}")
        st.caption(f"A day in this job: {d['day_in_life']}")

    st.write("### All domains")
    chart = pd.DataFrame(
        {"Match %": [results[d]["score"] for d in DOMAINS]},
        index=[DOMAINS[d]["name"] for d in DOMAINS],
    ).sort_values("Match %", ascending=False)
    st.bar_chart(chart, horizontal=True)


def roadmaps():
    st.title("🗺️ Roadmaps")
    if need_name():
        return
    d_id = st.selectbox("Choose a domain", list(DOMAINS), format_func=lambda k: DOMAINS[k]["name"])
    d = DOMAINS[d_id]
    st.write(d["about"])
    done = storage.done_steps(st.session_state.username, d_id)
    steps = d["roadmap"]
    st.progress(len(done) / len(steps), text=f"{len(done)} of {len(steps)} steps done")
    for i, s in enumerate(steps):
        checked = st.checkbox(f"**Step {i + 1}:** {s['step']}", value=i in done, key=f"{d_id}_{i}")
        st.caption(f"📚 [Free resource]({s['resource']})")
        if checked != (i in done):
            storage.set_step(st.session_state.username, d_id, i, checked)
            st.rerun()


def my_progress():
    st.title("📈 My progress")
    if need_name():
        return
    any_progress = False
    for d_id, d in DOMAINS.items():
        done = storage.done_steps(st.session_state.username, d_id)
        if done:
            any_progress = True
            pct = len(done) / len(d["roadmap"])
            st.write(f"{d['icon']} **{d['name']}** — {pct:.0%}")
            st.progress(pct)
    if not any_progress:
        st.info("You haven't ticked any roadmap steps yet. Open **Roadmaps** to start.")


{"Home": home, "Discover": discover, "My Results": my_results,
 "Roadmaps": roadmaps, "My Progress": my_progress}[page]()

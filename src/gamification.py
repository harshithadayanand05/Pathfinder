"""Daily streaks and achievement badges."""
from datetime import date, timedelta

from src import storage


def current_streak(days, today=None):
    """Number of consecutive active days ending today (or yesterday, so it isn't lost before you log in)."""
    today = today or date.today()
    day = today if today in days else today - timedelta(days=1)
    streak = 0
    while day in days:
        streak += 1
        day -= timedelta(days=1)
    return streak


def longest_streak(days):
    best = run = 0
    prev = None
    for d in sorted(days):
        run = run + 1 if prev and d - prev == timedelta(days=1) else 1
        best = max(best, run)
        prev = d
    return best


def badges(username, domains):
    """Returns a list of dicts: icon, name, how (to earn), earned (bool)."""
    days = storage.active_days(username)
    streak = longest_streak(days)
    done = storage.all_done_steps(username)
    total_steps = sum(len(s) for s in done.values())
    finished = [d for d, s in done.items() if d in domains and len(s) == len(domains[d]["roadmap"])]
    tests = storage.count_results(username)
    chats = storage.activity_total(username, "chat")
    interviews = storage.activity_total(username, "interview")
    resumes = storage.activity_total(username, "resume")
    goal = storage.get_goal(username)

    rules = [
        ("🧭", "Explorer", "Take the discovery test", tests >= 1),
        ("🔁", "Second Look", "Take the test 2 times", tests >= 2),
        ("👣", "First Step", "Complete 1 roadmap step", total_steps >= 1),
        ("🏃", "On the Move", "Complete 5 roadmap steps", total_steps >= 5),
        ("🚀", "Unstoppable", "Complete 15 roadmap steps", total_steps >= 15),
        ("🏆", "Roadmap Master", "Finish a whole roadmap", len(finished) >= 1),
        ("🔥", "3-Day Streak", "Be active 3 days in a row", streak >= 3),
        ("⚡", "7-Day Streak", "Be active 7 days in a row", streak >= 7),
        ("💬", "Curious Mind", "Ask the AI mentor 3 questions", chats >= 3),
        ("🎤", "Interview Ready", "Get feedback on 5 interview answers", interviews >= 5),
        ("📄", "Resume Polished", "Get your resume reviewed", resumes >= 1),
        ("🎯", "Goal Setter", "Set a career goal with a date", goal is not None),
    ]
    return [{"icon": i, "name": n, "how": h, "earned": e} for i, n, h, e in rules]


def points(username, domains):
    """Leaderboard points: 10 per roadmap step, 20 per test (max 3), 5 per active day, 15 per badge."""
    steps = sum(len(s) for s in storage.all_done_steps(username).values())
    tests = min(storage.count_results(username), 3)
    days = len(storage.active_days(username))
    earned = sum(b["earned"] for b in badges(username, domains))
    return 10 * steps + 20 * tests + 5 * days + 15 * earned

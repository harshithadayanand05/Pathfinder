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
    """Returns a list of dicts: icon (name in src/icons.py), name, how (to earn), earned (bool)."""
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
        ("compass", "Explorer", "Take the discovery test", tests >= 1),
        ("rotate-ccw", "Second Look", "Take the test 2 times", tests >= 2),
        ("footprints", "First Step", "Complete 1 roadmap step", total_steps >= 1),
        ("activity", "On the Move", "Complete 5 roadmap steps", total_steps >= 5),
        ("rocket", "Unstoppable", "Complete 15 roadmap steps", total_steps >= 15),
        ("flag", "Roadmap Master", "Finish a whole roadmap", len(finished) >= 1),
        ("flame", "3-Day Streak", "Be active 3 days in a row", streak >= 3),
        ("zap", "7-Day Streak", "Be active 7 days in a row", streak >= 7),
        ("message-circle", "Curious Mind", "Ask the AI mentor 3 questions", chats >= 3),
        ("mic", "Interview Ready", "Get feedback on 5 interview answers", interviews >= 5),
        ("file-check", "Resume Polished", "Get your resume reviewed", resumes >= 1),
        ("target", "Goal Setter", "Set a career goal with a date", goal is not None),
    ]
    return [{"icon": i, "name": n, "how": h, "earned": e} for i, n, h, e in rules]


def points(username, domains):
    """Leaderboard points: 10 per roadmap step, 20 per test (max 3), 5 per active day, 15 per badge."""
    steps = sum(len(s) for s in storage.all_done_steps(username).values())
    tests = min(storage.count_results(username), 3)
    days = len(storage.active_days(username))
    earned = sum(b["earned"] for b in badges(username, domains))
    return 10 * steps + 20 * tests + 5 * days + 15 * earned


MILESTONES = [3, 7, 14, 30, 50, 100, 200, 365]


def streak_status(days, today=None):
    """Everything the streak panel shows: current and best streak, whether today counts yet,
    the next milestone, and this week's active days (Monday first)."""
    today = today or date.today()
    cur = current_streak(days, today)
    nxt = next((m for m in MILESTONES if m > cur), cur + 100)
    monday = today - timedelta(days=today.weekday())
    week = [(monday + timedelta(days=i), (monday + timedelta(days=i)) in days) for i in range(7)]
    return dict(current=cur, best=longest_streak(days), today_done=today in days, next=nxt,
                to_next=nxt - cur, week=week, today=today)

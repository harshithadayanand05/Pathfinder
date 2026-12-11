"""Study planner: turns roadmap steps + daily study hours into finish dates."""
import math
from datetime import date, timedelta


def make_plan(steps, done, hours_per_day, days_per_week, start=None):
    """steps: roadmap list with 'hours'. done: set of finished step indexes.
    Returns (rows, finish_date). Each row: step number, step, hours, days, finish date."""
    start = start or date.today()
    hours_per_week = hours_per_day * days_per_week
    current = start
    rows = []
    for i, s in enumerate(steps):
        if i in done:
            continue
        hours = s.get("hours", 20)
        days = math.ceil(hours / hours_per_week * 7)
        current = current + timedelta(days=days)
        rows.append({"Step": i + 1, "What to learn": s["step"], "Hours": hours,
                     "Calendar days": days, "Finish by": current.strftime("%d %b %Y")})
    return rows, current

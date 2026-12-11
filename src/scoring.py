"""Turns quiz answers, task answers and enjoyment ratings into a match % per domain.

Final score for each domain (0-100):
    40% interest quiz  +  30% task correct  +  30% enjoyment of the task
"""

INTEREST_WEIGHT = 0.4
TASK_WEIGHT = 0.3
ENJOY_WEIGHT = 0.3


def calculate_scores(questions, interest_answers, task_answers, enjoyment, domain_ids):
    """
    interest_answers: list of chosen option index for each interest question
    task_answers:     dict {domain_id: chosen option index}
    enjoyment:        dict {domain_id: rating 1-5}
    Returns: dict {domain_id: {"score": float, "reasons": [str]}}
    """
    # 1. Interest points from the quiz
    interest = {d: 0 for d in domain_ids}
    for q, chosen in zip(questions["interest_questions"], interest_answers):
        if chosen is None:
            continue
        for d, points in q["options"][chosen]["domains"].items():
            if d in interest:
                interest[d] += points
    top_interest = max(interest.values()) or 1

    # 2. Task results
    tasks = {t["domain"]: t for t in questions["tasks"]}

    results = {}
    for d in domain_ids:
        reasons = []
        interest_part = interest[d] / top_interest
        if interest_part >= 0.7:
            reasons.append("Your quiz answers pointed strongly towards this area.")

        task = tasks.get(d)
        correct = task is not None and task_answers.get(d) == task["answer"]
        if correct:
            reasons.append(f"You solved the '{task['title']}' task correctly.")

        rating = enjoyment.get(d, 3)
        enjoy_part = (rating - 1) / 4  # 1..5 -> 0..1
        if rating >= 4:
            reasons.append(f"You enjoyed this task ({rating}/5).")

        score = 100 * (INTEREST_WEIGHT * interest_part
                       + TASK_WEIGHT * (1 if correct else 0)
                       + ENJOY_WEIGHT * enjoy_part)
        results[d] = {"score": round(score, 1), "reasons": reasons}
    return results


def top_matches(results, n=3):
    """Return the n best domain ids, highest score first."""
    return sorted(results, key=lambda d: results[d]["score"], reverse=True)[:n]

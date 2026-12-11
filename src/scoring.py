"""Turns quiz answers, task results and enjoyment ratings into a match % per domain.

Final score for each domain (0-100):
    40% interest quiz  +  30% tasks correct  +  30% enjoyment of the tasks
"""

INTEREST_WEIGHT = 0.4
TASK_WEIGHT = 0.3
ENJOY_WEIGHT = 0.3


def interest_points(questions, interest_answers, domain_ids):
    """interest_answers: list of chosen option index (or None) per interest question."""
    points = {d: 0 for d in domain_ids}
    for q, chosen in zip(questions["interest_questions"], interest_answers):
        if chosen is None:
            continue
        for d, p in q["options"][chosen]["domains"].items():
            if d in points:
                points[d] += p
    return points


def calculate_scores(questions, interest_answers, task_results, enjoyment, domain_ids):
    """
    task_results: dict {domain_id: [True/False for each task attempted]}
    enjoyment:    dict {domain_id: [rating 1-5 for each task attempted]}
    Returns: dict {domain_id: {"score": float, "reasons": [str]}}
    """
    points = interest_points(questions, interest_answers, domain_ids)
    top = max(points.values()) or 1

    results = {}
    for d in domain_ids:
        reasons = []
        interest_part = points[d] / top
        if interest_part >= 0.7:
            reasons.append("Your quiz answers pointed strongly towards this area.")

        attempts = task_results.get(d, [])
        task_part = sum(attempts) / len(attempts) if attempts else 0
        if attempts and task_part == 1:
            reasons.append(f"You solved all {len(attempts)} task(s) correctly.")
        elif attempts and task_part > 0:
            reasons.append(f"You solved {sum(attempts)} of {len(attempts)} tasks.")

        ratings = enjoyment.get(d, [])
        avg = sum(ratings) / len(ratings) if ratings else 3
        enjoy_part = (avg - 1) / 4  # 1..5 -> 0..1
        if avg >= 4:
            reasons.append(f"You really enjoyed these tasks ({avg:.1f}/5).")

        score = 100 * (INTEREST_WEIGHT * interest_part
                       + TASK_WEIGHT * task_part
                       + ENJOY_WEIGHT * enjoy_part)
        results[d] = {"score": round(score, 1), "reasons": reasons}
    return results


def top_matches(results, n=3):
    """Return the n best domain ids, highest score first."""
    return sorted(results, key=lambda d: results[d]["score"], reverse=True)[:n]

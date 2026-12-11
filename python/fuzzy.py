import json
from pathlib import Path
import knowledge_base as kb


with open(Path(__file__).parent / "data" / "fuzzy_rules.json", encoding="utf-8") as file:
    fuzzy_rules = json.load(file)


# Membership helpers
def trimf(x, a, b, c):
    if x <= a or x >= c:
        return 1.0 if (x == b and (a == b or b == c)) else 0.0
    if x == b:
        return 1.0
    if x < b:
        return (x - a) / (b - a)
    return (c - x) / (c - b)


def trapmf(x, a, b, c, d):
    if x <= a or x >= d:
        if (x == a and a == b) or (x == d and c == d):
            return 1.0
        return 0.0
    if b <= x <= c:
        return 1.0
    if x < b:
        return (x - a) / (b - a)
    return (d - x) / (d - c)


# Fuzzification functions
def fuzzify_priority(value):
    return {
        "low": round(trapmf(value, 0, 0, 2, 4), 4),
        "medium": round(trimf(value, 2, 5, 8), 4),
        "high": round(trapmf(value, 6, 8, 10, 10), 4),
    }


def fuzzify_distance(value):
    if value is None:
        return {"near": 0.0, "medium": 0.0, "far": 1.0}
    return {
        "near": round(trapmf(value, 0, 0, 3, 6), 4),
        "medium": round(trimf(value, 4, 8, 12), 4),
        "far": round(trapmf(value, 10, 14, 30, 30), 4),
    }


def fuzzify_capacity(fullness):
    return {
        "low": round(trapmf(fullness, 0.0, 0.0, 0.2, 0.4), 4),
        "medium": round(trimf(fullness, 0.3, 0.55, 0.75), 4),
        "almost_full": round(trimf(fullness, 0.65, 0.85, 0.99), 4),
        "full": round(trapmf(fullness, 0.9, 1.0, 1.0, 1.0), 4),
    }


# Defuzzification (weighted average of output centroids)
COLLECTION_OUTPUTS = {
    "high": 90.0,
    "medium": 55.0,
    "low": 20.0,
}

SHELF_OUTPUTS = {
    "suitable": 90.0,
    "acceptable": 60.0,
    "avoid": 10.0,
}


def _defuzzify(activations, outputs):
    total_weight = sum(activations.values())
    if total_weight == 0:
        return 0.0
    weighted_sum = sum(strength * outputs[label] for label, strength in activations.items())
    return round(weighted_sum / total_weight, 2)


def _dominant_label(memberships):
    return max(memberships, key=memberships.get)


# Evaluation functions
def evaluate_book_collection(book):
    priority = kb.PriorityOf(book)
    distance = kb.DistanceToBook(kb.robot, book)

    p_fuzzy = fuzzify_priority(priority)
    d_fuzzy = fuzzify_distance(distance)

    activations = {label: 0.0 for label in COLLECTION_OUTPUTS}
    fired_rules = []

    for rule in fuzzy_rules["book_collection"]:
        cond = rule["if"]
        label = rule["then"]
        strength = min(p_fuzzy[cond["priority"]], d_fuzzy[cond["distance"]])
        if strength > 0:
            activations[label] = max(activations[label], strength)
            fired_rules.append((cond, label, round(strength, 4)))

    score = _defuzzify(activations, COLLECTION_OUTPUTS)
    return {
        "book": book,
        "priority": priority,
        "distance": distance,
        "priority_fuzzy": p_fuzzy,
        "distance_fuzzy": d_fuzzy,
        "activations": activations,
        "decision": _dominant_label(activations) if any(activations.values()) else "low",
        "score": score,
        "fired_rules": fired_rules,
    }


def evaluate_shelf_selection(shelf):
    fullness = kb.ShelfFullness(shelf)
    c_fuzzy = fuzzify_capacity(fullness)

    activations = {label: 0.0 for label in SHELF_OUTPUTS}
    fired_rules = []

    for rule in fuzzy_rules["shelf_selection"]:
        cond = rule["if"]
        label = rule["then"]
        strength = c_fuzzy[cond["capacity"]]
        if strength > 0:
            activations[label] = max(activations[label], strength)
            fired_rules.append((cond, label, round(strength, 4)))

    score = _defuzzify(activations, SHELF_OUTPUTS)
    return {
        "shelf": shelf,
        "load": kb.ShelfLoad(shelf),
        "capacity": kb.ShelfCapacity(shelf),
        "fullness": round(fullness, 2),
        "capacity_fuzzy": c_fuzzy,
        "activations": activations,
        "decision": _dominant_label(activations) if any(activations.values()) else "avoid",
        "score": score,
        "fired_rules": fired_rules,
    }


def select_best_book(candidates=None):
    if candidates is None:
        candidates = [
            b for b in kb.books
            if kb.LocationOf(b) in kb.tables
            and not any(kb.BorrowedBy(b, u) for u in kb.users)
        ]

    if not candidates:
        return None

    evaluations = [evaluate_book_collection(b) for b in candidates]
    evaluations.sort(key=lambda item: item["score"], reverse=True)
    return evaluations[0], evaluations


def select_best_shelf(candidates=None):
    if candidates is None:
        candidates = list(kb.shelves)

    available = [s for s in candidates if kb.ShelfLoad(s) < kb.ShelfCapacity(s)]
    if not available:
        return None

    evaluations = [evaluate_shelf_selection(s) for s in available]
    evaluations.sort(key=lambda item: item["score"], reverse=True)
    return evaluations[0], evaluations

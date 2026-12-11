import json
from pathlib import Path
import knowledge_base as kb
import ontology
import fuzzy


with open(Path(__file__).parent / "data" / "production_rules.json", encoding="utf-8") as file:
    production_rules = json.load(file)


def initial_facts(book):
    facts = set()

    if not ontology.is_a(book, "Book"):
        return facts

    loc = kb.LocationOf(book)

    if ontology.is_a(loc, "Table"):
        facts.add("OnTable")

    if any(kb.OnShelf(book, shelf) for shelf in ontology.get_instances("Shelf")):
        facts.add("OnShelf")

    if any(kb.BorrowedBy(book, user) for user in ontology.get_instances("User")):
        facts.add("Borrowed")
    else:
        facts.add("NotBorrowed")

    if any(kb.ReservedFor(book, user) for user in ontology.get_instances("User")):
        facts.add("ReservedFor")
    else:
        facts.add("NotReserved")

    if ontology.is_a(loc, "Table") or ontology.is_a(loc, "Shelf"):
        facts.add("InLibrary")

        if kb.At(kb.robot, loc):
            facts.add("RobotAtBook")

    if kb.robot_holding[kb.robot] is None:
        facts.add("EmptyHanded")

    if kb.Holding(kb.robot, book):
        facts.add("Holding")

    if ontology.is_a(kb.robot_location[kb.robot], "Shelf"):
        facts.add("RobotAtShelf")

    return facts


def derive(facts):
    facts = set(facts)
    steps = []

    while True:
        new_facts = set()

        for rule in production_rules:
            if all(condition in facts for condition in rule["if"]):
                conclusion = rule["then"]

                if conclusion not in facts and conclusion not in new_facts:
                    new_facts.add(conclusion)
                    steps.append((rule["if"], conclusion))

        if not new_facts:
            break

        facts.update(new_facts)

    return facts, steps


def forward_chaining(start):
    results = {}

    for book in kb.books:
        known = initial_facts(book)

        if start not in known:
            continue

        _, steps = derive(known)
        results[book] = steps

    return results


def prove_goal(goal, book):
    facts = initial_facts(book)

    def prove(condition, visited):
        if condition in facts:
            return True

        if condition in visited:
            return False

        for rule in production_rules:
            if rule["then"] == condition:
                if all(prove(c, visited | {condition}) for c in rule["if"]):
                    return True

        return False

    return prove(goal, set())


def backward_chaining(goal):
    return [book for book in ontology.get_instances("Book") if prove_goal(goal, book)]


def ontology_facts(individual):
    cls = ontology.get_class(individual)
    if cls is None:
        return {}

    return {
        "class": cls,
        "superclasses": ontology.get_superclasses(cls),
        "properties": ontology.get_properties(individual),
        "relations": ontology.get_relations(individual),
    }


def hybrid_reasoning(goal="NeedsSorting"):
    matching_books = backward_chaining(goal)
    book_decisions = []

    for book in matching_books:
        derived, steps = derive(initial_facts(book))
        fuzzy_eval = fuzzy.evaluate_book_collection(book)
        book_decisions.append({
            "book": book,
            "ontology_class": ontology.get_class(book),
            "relations": ontology.get_relations(book),
            "symbolic_facts": sorted(derived),
            "chaining_steps": steps,
            "fuzzy": fuzzy_eval,
        })

    book_decisions.sort(key=lambda item: item["fuzzy"]["score"], reverse=True)
    shelf_result = fuzzy.select_best_shelf()

    return {
        "goal": goal,
        "books": book_decisions,
        "recommended_book": book_decisions[0] if book_decisions else None,
        "recommended_shelf": shelf_result[0] if shelf_result else None,
        "shelves": shelf_result[1] if shelf_result else [],
    }
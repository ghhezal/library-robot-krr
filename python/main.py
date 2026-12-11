import knowledge_base as kb
import ontology
import fuzzy
from rules import move, pick_up, place_on_shelf, auto_sort, smart_auto_sort
from chaining import (
    initial_facts,
    forward_chaining,
    backward_chaining,
    ontology_facts,
    hybrid_reasoning,
)


def show_library():
    print("\n=== Library State ===")

    for book in kb.books:
        print(f"{book} (priority={kb.PriorityOf(book)}): {kb.LocationOf(book)}")

    print("\nShelves:")
    for shelf in kb.shelves:
        print(f"  {shelf}: {kb.ShelfLoad(shelf)}/{kb.ShelfCapacity(shelf)} (fullness={kb.ShelfFullness(shelf):.2f})")

    print(f"\nRobot location: {kb.robot_location[kb.robot]}")
    print(f"Robot holding: {kb.robot_holding[kb.robot] or 'Nothing'}")


def show_ontology():
    print("\n=== Library Ontology ===")
    for parent, subs in ontology.SUBCLASSES.items():
        print(f"{parent} -> {', '.join(subs)}")

    individuals = (
        kb.books + kb.copies + kb.shelves + kb.tables + kb.rooms + kb.users + [kb.robot]
    )
    print("\nAvailable individuals:", ", ".join(individuals))
    target = input("Inspect individual (or press Enter for all classes): ").strip()

    if not target:
        for cls in ["Book", "BookCopy", "Shelf", "Table", "Room", "User", "Robot"]:
            print(f"{cls}: {', '.join(ontology.get_instances(cls))}")
        return

    info = ontology_facts(target)
    if not info:
        print("Unknown individual.")
        return

    print(f"\nIndividual: {target}")
    print(f"Class: {info['class']}")
    print(f"Superclasses: {' -> '.join(info['superclasses'])}")
    print(f"Properties: {info['properties']}")
    if info["relations"]:
        print("Relations:")
        for rel, obj in info["relations"]:
            print(f"  {rel} -> {obj}")
    else:
        print("Relations: None")


def show_fuzzy_analysis():
    print("\n=== Fuzzy & Hybrid Reasoning ===")
    analysis = hybrid_reasoning("NeedsSorting")

    print("\nBook Collection Scores (all books):")
    for book in kb.books:
        res = fuzzy.evaluate_book_collection(book)
        print(
            f"- {book}: priority={res['priority']}, distance={res['distance']}, "
            f"decision={res['decision']}, score={res['score']}"
        )

    print("\nShelf Selection Scores:")
    for shelf in kb.shelves:
        res = fuzzy.evaluate_shelf_selection(shelf)
        print(
            f"- {shelf}: load={res['load']}/{res['capacity']} ({res['fullness']}), "
            f"decision={res['decision']}, score={res['score']}"
        )

    print("\nHybrid Recommendation (NeedsSorting + Fuzzy):")
    if analysis["recommended_book"]:
        rec_b = analysis["recommended_book"]
        print(
            f"  Best book to collect: {rec_b['book']} "
            f"(score={rec_b['fuzzy']['score']}, decision={rec_b['fuzzy']['decision']})"
        )
    else:
        print("  No books currently need sorting.")

    if analysis["recommended_shelf"]:
        rec_s = analysis["recommended_shelf"]
        print(
            f"  Best shelf to place on: {rec_s['shelf']} "
            f"(score={rec_s['score']}, decision={rec_s['decision']})"
        )
    else:
        print("  No available shelf found.")


def run_scenarios():
    print("\n=== Library Scenarios ===")

    # Save current state
    saved_state = (
        dict(kb.book_locations),
        dict(kb.book_priority),
        set(kb.on_shelf),
        dict(kb.robot_location),
        dict(kb.robot_holding),
        dict(kb.shelf_capacity),
    )

    try:
        # Scenario 1: High priority near book vs low priority far book
        print("\n[Scenario 1] High-priority near book vs low-priority far book")
        kb.robot_location[kb.robot] = "Room1"
        kb.robot_holding[kb.robot] = None
        kb.book_locations.update({"BookA": "Table2", "BookB": "Table1"})
        kb.book_priority.update({"BookA": 2, "BookB": 9})
        kb.on_shelf.clear()
        res1 = hybrid_reasoning("NeedsSorting")
        for b in res1["books"]:
            print(f"  {b['book']}: dist={b['fuzzy']['distance']}, prio={b['fuzzy']['priority']}, score={b['fuzzy']['score']} ({b['fuzzy']['decision']})")
        if res1["recommended_book"]:
            print(f"  -> Robot selects: {res1['recommended_book']['book']}")

        # Scenario 2: Almost-full shelf vs empty shelf
        print("\n[Scenario 2] Shelf almost full vs low-load shelf")
        kb.shelf_capacity.update({"Shelf1": 5, "Shelf2": 5})
        kb.on_shelf.clear()
        kb.on_shelf.update({("BookA", "Shelf1"), ("X1", "Shelf1"), ("X2", "Shelf1"), ("X3", "Shelf1")})
        for s in kb.shelves:
            ev = fuzzy.evaluate_shelf_selection(s)
            print(f"  {s}: fullness={ev['fullness']}, decision={ev['decision']}, score={ev['score']}")
        best_s, _ = fuzzy.select_best_shelf()
        print(f"  -> Robot selects: {best_s['shelf']} (avoids almost_full Shelf1)")

        # Scenario 3: Smart auto-sort execution
        print("\n[Scenario 3] Smart auto-sort execution")
        kb.on_shelf.clear()
        kb.on_shelf.add(("BookA", "Shelf1"))
        kb.book_locations.update({"BookA": "Shelf1", "BookB": "Table1", "BookC": "Borrowed"})
        kb.book_priority.update({"BookA": 3, "BookB": 8, "BookC": 5})
        kb.robot_location[kb.robot] = "Room1"
        kb.robot_holding[kb.robot] = None
        actions = smart_auto_sort()
        for act in actions:
            print(
                f"  Sorted {act['book']} from {act['from']} -> {act['shelf']} "
                f"(book_score={act['book_score']}, shelf_score={act['shelf_score']})"
            )
    finally:
        # Restore original state
        locs, prios, shelf_set, r_loc, r_hold, caps = saved_state
        kb.book_locations.clear()
        kb.book_locations.update(locs)
        kb.book_priority.clear()
        kb.book_priority.update(prios)
        kb.on_shelf.clear()
        kb.on_shelf.update(shelf_set)
        kb.robot_location.clear()
        kb.robot_location.update(r_loc)
        kb.robot_holding.clear()
        kb.robot_holding.update(r_hold)
        kb.shelf_capacity.clear()
        kb.shelf_capacity.update(caps)


def main():
    queries = [
        "NeedsSorting",
        "RequiresCollection",
        "Unavailable",
        "Reserved",
        "Available",
        "CanPickUp",
        "ReadyToSort",
        "CanPlace"
    ]

    while True:
        print("\n========== LIBRARY ROBOT ==========")
        print("1. Show library state")
        print("2. Move robot")
        print("3. Pick up book")
        print("4. Place book on shelf")
        print("5. Forward chaining")
        print("6. Backward chaining")
        print("7. Automatically sort books (fixed shelf)")
        print("8. Inspect ontology")
        print("9. Fuzzy & hybrid reasoning")
        print("10. Smart auto-sort (ontology + fuzzy)")
        print("11. Run library scenarios")
        print("0. Exit")

        choice = input("\nChoose an option: ").strip()

        if choice == "1":
            show_library()

        elif choice == "2":
            print("\nAvailable locations:")
            print(", ".join(kb.rooms + kb.tables + kb.shelves))

            location = input("\nMove to: ").strip()

            if move(location):
                print(f"Robot successfully moved to {location}.")
            else:
                print("Invalid location.")

        elif choice == "3":
            print("\nBooks:", ", ".join(kb.books))
            book = input("Pick up: ").strip()

            if pick_up(book):
                print(f"Robot successfully picked up {book}.")
            else:
                print("Cannot pick up this book.")

        elif choice == "4":
            print("\nBooks:", ", ".join(kb.books))
            book = input("Book to place: ").strip()

            print("Shelves:", ", ".join(kb.shelves))
            shelf = input("Place on shelf: ").strip()

            if place_on_shelf(book, shelf):
                print(f"Robot placed {book} on {shelf}.")
            else:
                print("Cannot place this book on that shelf.")

        elif choice == "5":
            print("\n=== Forward Chaining ===")

            available_facts = sorted(set().union(
                *(initial_facts(book) for book in kb.books)
            ))

            for i, fact in enumerate(available_facts, 1):
                print(f"{i}. {fact}")

            fact_choice = input("\nChoose a starting fact: ").strip()

            if not fact_choice.isdigit() or not 1 <= int(fact_choice) <= len(available_facts):
                print("Invalid fact.")
                continue

            start = available_facts[int(fact_choice) - 1]
            results = forward_chaining(start)

            print(f"\nStarting condition: {start}")

            if results:
                for book, steps in results.items():
                    print(f"\n{book}:")
                    print(f"  {start}")

                    if steps:
                        for conditions, conclusion in steps:
                            print(f"  IF {' AND '.join(conditions)} THEN {conclusion}")
                    else:
                        print("  No new conclusions.")
            else:
                print("No matching books.")

        elif choice == "6":
            print("\n=== Backward Chaining ===")

            for i, query in enumerate(queries, 1):
                print(f"{i}. {query}")

            query_choice = input("\nChoose a goal: ").strip()

            if not query_choice.isdigit() or not 1 <= int(query_choice) <= len(queries):
                print("Invalid goal.")
                continue

            goal = queries[int(query_choice) - 1]
            results = backward_chaining(goal)

            print(f"\nGoal: {goal}")
            print("\nMatching books:")

            if results:
                for book in results:
                    print(f"- {book}")
            else:
                print("No matching books found.")

            print(f"\nTotal: {len(results)} book(s)")

        elif choice == "7":
            print("\n=== Automatic Book Sorting ===")
            print("Available shelves:", ", ".join(kb.shelves))

            shelf = input("Destination shelf: ").strip()

            if shelf not in kb.shelves:
                print("Invalid shelf.")
                continue

            sorted_books = auto_sort(shelf)

            if sorted_books:
                for book in sorted_books:
                    print(f"Robot sorted {book} onto {shelf}.")
            else:
                print("No books were sorted.")

        elif choice == "8":
            show_ontology()

        elif choice == "9":
            show_fuzzy_analysis()

        elif choice == "10":
            print("\n=== Smart Auto-Sort (Ontology + Fuzzy) ===")
            actions = smart_auto_sort()

            if actions:
                for act in actions:
                    print(
                        f"Robot sorted {act['book']} from {act['from']} onto {act['shelf']} "
                        f"(book_score={act['book_score']}, shelf_score={act['shelf_score']})."
                    )
            else:
                print("No books were sorted.")

        elif choice == "11":
            run_scenarios()

        elif choice == "0":
            print("\nExiting Library Robot...")
            break

        else:
            print("Invalid option. Please try again.")


if __name__ == "__main__":
    main()
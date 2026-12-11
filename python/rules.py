import knowledge_base as kb
import ontology
import fuzzy


def move(location):
    if not ontology.is_a(location, "Location"):
        return False

    kb.robot_location[kb.robot] = location
    return True


def pick_up(book):
    if not ontology.is_a(book, "Book"):
        return False

    if kb.robot_holding[kb.robot] is not None:
        return False

    loc = kb.LocationOf(book)
    if not (ontology.is_a(loc, "Table") or ontology.is_a(loc, "Shelf")):
        return False

    if not kb.At(kb.robot, loc):
        return False

    if any(kb.BorrowedBy(book, u) for u in ontology.get_instances("User")):
        return False

    kb.robot_holding[kb.robot] = book
    kb.book_locations[book] = None
    kb.on_shelf = {(b, s) for b, s in kb.on_shelf if b != book}

    return True


def place_on_shelf(book, shelf):
    if not ontology.is_a(shelf, "Shelf"):
        return False

    if not kb.Holding(kb.robot, book):
        return False

    if not kb.At(kb.robot, shelf):
        return False

    if kb.ShelfLoad(shelf) >= kb.ShelfCapacity(shelf):
        return False

    kb.on_shelf.add((book, shelf))
    kb.book_locations[book] = shelf
    kb.robot_holding[kb.robot] = None

    return True


def auto_sort(shelf):
    from chaining import backward_chaining

    if not ontology.is_a(shelf, "Shelf"):
        return []

    if kb.robot_holding[kb.robot] is not None:
        return []

    sorted_books = []
    candidates = backward_chaining("NeedsSorting")

    while candidates:
        selection = fuzzy.select_best_book(candidates)
        if not selection:
            break

        best_eval, _ = selection
        book = best_eval["book"]
        candidates.remove(book)

        location = kb.LocationOf(book)
        if not move(location) or not pick_up(book):
            continue

        move(shelf)

        if place_on_shelf(book, shelf):
            sorted_books.append(book)
        else:
            break

    return sorted_books


def smart_auto_sort(allow_avoid=False):
    from chaining import backward_chaining

    if kb.robot_holding[kb.robot] is not None:
        return []

    actions = []
    candidates = backward_chaining("NeedsSorting")

    while candidates:
        book_sel = fuzzy.select_best_book(candidates)
        if not book_sel:
            break

        best_book, _ = book_sel
        book = best_book["book"]
        candidates.remove(book)

        shelf_sel = fuzzy.select_best_shelf()
        if not shelf_sel:
            break

        best_shelf, _ = shelf_sel
        if not allow_avoid and best_shelf["decision"] == "avoid":
            continue

        shelf = best_shelf["shelf"]
        location = kb.LocationOf(book)

        if not move(location) or not pick_up(book):
            continue

        move(shelf)

        if place_on_shelf(book, shelf):
            actions.append({
                "book": book,
                "from": location,
                "shelf": shelf,
                "book_score": best_book["score"],
                "book_decision": best_book["decision"],
                "shelf_score": best_shelf["score"],
                "shelf_decision": best_shelf["decision"],
            })

    return actions
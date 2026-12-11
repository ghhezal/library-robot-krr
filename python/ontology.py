import knowledge_base as kb


# Class hierarchy: parent -> direct subclasses
SUBCLASSES = {
    "Entity": ["Item", "Location", "Agent"],
    "Item": ["Book", "BookCopy"],
    "Location": ["Room", "Shelf", "Table"],
    "Agent": ["User", "Robot"],
}

 
def _direct_instances(cls):
    mapping = {
        "Book": kb.books,
        "BookCopy": kb.copies,
        "Shelf": kb.shelves,
        "Table": kb.tables,
        "Room": kb.rooms,
        "User": kb.users,
        "Robot": [kb.robot],
    }
    return list(mapping.get(cls, []))


def get_subclasses(cls):
    result = []
    for sub in SUBCLASSES.get(cls, []):
        result.append(sub)
        result.extend(get_subclasses(sub))
    return result


def get_superclasses(cls):
    result = []
    for parent, subs in SUBCLASSES.items():
        if cls in subs:
            result.append(parent)
            result.extend(get_superclasses(parent))
    return result


def is_subclass(sub, parent):
    if sub == parent:
        return True
    return sub in get_subclasses(parent)


def get_instances(cls):
    instances = _direct_instances(cls)
    for sub in get_subclasses(cls):
        instances.extend(_direct_instances(sub))
    return instances


def get_class(individual):
    for cls in ["Book", "BookCopy", "Shelf", "Table", "Room", "User", "Robot"]:
        if individual in _direct_instances(cls):
            return cls
    return None


def is_a(individual, cls):
    ind_cls = get_class(individual)
    if ind_cls is None:
        return False
    return is_subclass(ind_cls, cls)


def get_properties(individual):
    cls = get_class(individual)
    props = {"class": cls}

    if cls == "Book":
        props["priority"] = kb.PriorityOf(individual)
        props["location"] = kb.LocationOf(individual)
    elif cls == "Shelf":
        props["capacity"] = kb.ShelfCapacity(individual)
        props["load"] = kb.ShelfLoad(individual)
        props["fullness"] = round(kb.ShelfFullness(individual), 2)
    elif cls == "Robot":
        props["location"] = kb.robot_location.get(individual)
        props["holding"] = kb.robot_holding.get(individual)

    if is_a(individual, "Location") and individual in kb.location_coords:
        props["coords"] = kb.location_coords[individual]

    return props


def get_relations(individual):
    relations = []
    cls = get_class(individual)

    if cls == "Book":
        loc = kb.LocationOf(individual)
        if loc:
            relations.append(("locatedAt", loc))
        for copy in kb.CopyOf(individual):
            relations.append(("hasCopy", copy))
        for b, u in kb.borrowed_by:
            if b == individual:
                relations.append(("borrowedBy", u))
        for b, u in kb.reserved_for:
            if b == individual:
                relations.append(("reservedFor", u))

    elif cls == "BookCopy":
        for book, copy_list in kb.book_copies.items():
            if individual in copy_list:
                relations.append(("isCopyOf", book))

    elif cls == "Shelf":
        for b, s in kb.on_shelf:
            if s == individual:
                relations.append(("contains", b))

    elif cls == "Table":
        for b, loc in kb.book_locations.items():
            if loc == individual:
                relations.append(("holds", b))

    elif cls == "User":
        for b, u in kb.borrowed_by:
            if u == individual:
                relations.append(("borrows", b))
        for b, u in kb.reserved_for:
            if u == individual:
                relations.append(("reserves", b))

    elif cls == "Robot":
        relations.append(("at", kb.robot_location.get(individual)))
        if kb.robot_holding.get(individual):
            relations.append(("holding", kb.robot_holding[individual]))

    return relations

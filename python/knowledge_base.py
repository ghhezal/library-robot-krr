import math


# Objects
books = ["BookA", "BookB", "BookC"]
shelves = ["Shelf1", "Shelf2"]
tables = ["Table1", "Table2"]
rooms = ["Room1", "Room2"]
users = ["Amine", "Mohamed"]
copies = ["CopyA1", "CopyB1", "CopyC1"]
robot = "Robot1"


# Facts
on_shelf = {
    ("BookA", "Shelf1")
}
 
borrowed_by = {
    ("BookC", "Amine")
}

reserved_for = {
    ("BookB", "Mohamed")
}

robot_location = {
    "Robot1": "Room1"
}

robot_holding = {
    "Robot1": None
}

book_copies = {
    "BookA": ["CopyA1"],
    "BookB": ["CopyB1"],
    "BookC": ["CopyC1"]
}

book_locations = {
    "BookA": "Shelf1",
    "BookB": "Table1",
    "BookC": "Borrowed"
}

# Fuzzy / numeric properties
book_priority = {
    "BookA": 3,
    "BookB": 8,
    "BookC": 5
}

shelf_capacity = {
    "Shelf1": 5,
    "Shelf2": 5
}

location_coords = {
    "Room1": (0, 0),
    "Room2": (12, 0),
    "Table1": (3, 2),
    "Table2": (10, 4),
    "Shelf1": (4, 8),
    "Shelf2": (14, 8)
}


# Predicates
def Book(x):
    return x in books


def OnShelf(b, s):
    return (b, s) in on_shelf


def BorrowedBy(b, p):
    return (b, p) in borrowed_by


def ReservedFor(b, u):
    return (b, u) in reserved_for


def At(r, loc):
    return robot_location.get(r) == loc


def Holding(r, b):
    return robot_holding.get(r) == b


# Functions
def CopyOf(b):
    return book_copies.get(b, [])


def LocationOf(b):
    return book_locations.get(b)


def PriorityOf(b):
    return book_priority.get(b, 0)


def ShelfLoad(s):
    return sum(1 for _, shelf in on_shelf if shelf == s)


def ShelfCapacity(s):
    return shelf_capacity.get(s, 0)


def ShelfFullness(s):
    cap = ShelfCapacity(s)
    if cap <= 0:
        return 1.0
    return min(1.0, ShelfLoad(s) / cap)


def DistanceBetween(loc1, loc2):
    if loc1 not in location_coords or loc2 not in location_coords:
        return None
    x1, y1 = location_coords[loc1]
    x2, y2 = location_coords[loc2]
    return round(math.hypot(x2 - x1, y2 - y1), 2)


def DistanceToBook(r, b):
    r_loc = robot_location.get(r)
    b_loc = LocationOf(b)
    return DistanceBetween(r_loc, b_loc)

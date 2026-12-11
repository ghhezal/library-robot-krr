% =========================================
% 1. ONTOLOGY (Classes, Subclasses, Instances)
% =========================================

subclass(item, entity).
subclass(location, entity).
subclass(agent, entity).

subclass(book, item).
subclass(book_copy, item).

subclass(room, location).
subclass(shelf, location).
subclass(table, location).

subclass(user, agent).
subclass(robot, agent).

% Individuals
instance_of(bookA, book).
instance_of(bookB, book).
instance_of(bookC, book).

instance_of(copyA1, book_copy).
instance_of(copyB1, book_copy).
instance_of(copyC1, book_copy).

instance_of(shelf1, shelf).
instance_of(shelf2, shelf).

instance_of(table1, table).
instance_of(table2, table).

instance_of(room1, room).
instance_of(room2, room).

instance_of(amine, user).
instance_of(mohamed, user).

instance_of(robot1, robot).

% Ontology reasoning
superclass(Sub, Parent) :- subclass(Sub, Parent).
superclass(Sub, Ancestor) :- subclass(Sub, Mid), superclass(Mid, Ancestor).

is_a(X, Class) :- instance_of(X, Class).
is_a(X, Class) :- instance_of(X, Sub), superclass(Sub, Class).


% =========================================
% 2. KNOWLEDGE BASE (Facts & Properties)
% =========================================

on_shelf(bookA, shelf1).
borrowed_by(bookC, amine).
reserved_for(bookB, mohamed).

copy_of(copyA1, bookA).
copy_of(copyB1, bookB).
copy_of(copyC1, bookC).

book_location(bookA, shelf1).
book_location(bookB, table1).
book_location(bookC, borrowed).

robot_at(robot1, room1).
empty_handed(robot1).

% Numeric properties
book_priority(bookA, 3).
book_priority(bookB, 8).
book_priority(bookC, 5).

shelf_load(shelf1, 1).
shelf_capacity(shelf1, 5).
shelf_load(shelf2, 0).
shelf_capacity(shelf2, 5).

coords(room1, 0, 0).
coords(room2, 12, 0).
coords(table1, 3, 2).
coords(table2, 10, 4).
coords(shelf1, 4, 8).
coords(shelf2, 14, 8).


% =========================================
% 3. PRODUCTION RULES (Symbolic Reasoning)
% =========================================

needs_sorting(B) :-
    book_location(B, L),
    is_a(L, table).

requires_collection(B) :-
    needs_sorting(B).

unavailable(B) :-
    borrowed_by(B, _).

reserved(B) :-
    reserved_for(B, _).

available(B) :-
    on_shelf(B, _),
    \+ borrowed_by(B, _),
    \+ reserved_for(B, _).

can_pick_up(R, B) :-
    is_a(R, robot),
    book_location(B, L),
    is_a(L, location),
    robot_at(R, L),
    empty_handed(R),
    \+ borrowed_by(B, _).


% =========================================
% 4. FUZZY CONCEPTS & FUZZY RULES
% =========================================

% Book priority levels
priority_level(B, high)   :- book_priority(B, P), P >= 7.
priority_level(B, medium) :- book_priority(B, P), P >= 4, P < 7.
priority_level(B, low)    :- book_priority(B, P), P < 4.

% Euclidean distance from robot to book
distance_to_book(R, B, D) :-
    robot_at(R, RLoc),
    book_location(B, BLoc),
    coords(RLoc, X1, Y1),
    coords(BLoc, X2, Y2),
    D is sqrt((X2 - X1)^2 + (Y2 - Y1)^2).

distance_level(R, B, near)   :- distance_to_book(R, B, D), D =< 5.
distance_level(R, B, medium) :- distance_to_book(R, B, D), D > 5, D =< 10.
distance_level(R, B, far)    :- distance_to_book(R, B, D), D > 10.

% Shelf fullness levels
shelf_fullness_level(S, low)         :- shelf_load(S, L), shelf_capacity(S, C), F is L / C, F < 0.4.
shelf_fullness_level(S, medium)      :- shelf_load(S, L), shelf_capacity(S, C), F is L / C, F >= 0.4, F < 0.75.
shelf_fullness_level(S, almost_full) :- shelf_load(S, L), shelf_capacity(S, C), F is L / C, F >= 0.75, F < 1.0.
shelf_fullness_level(S, full)        :- shelf_load(S, L), shelf_capacity(S, C), F is L / C, F >= 1.0.

% Fuzzy rules: book collection
collect_decision(R, B, high)   :- priority_level(B, high),   distance_level(R, B, near).
collect_decision(R, B, high)   :- priority_level(B, high),   distance_level(R, B, medium).
collect_decision(R, B, medium) :- priority_level(B, high),   distance_level(R, B, far).
collect_decision(R, B, high)   :- priority_level(B, medium), distance_level(R, B, near).
collect_decision(R, B, medium) :- priority_level(B, medium), distance_level(R, B, medium).
collect_decision(R, B, low)    :- priority_level(B, medium), distance_level(R, B, far).
collect_decision(R, B, medium) :- priority_level(B, low),    distance_level(R, B, near).
collect_decision(R, B, low)    :- priority_level(B, low),    distance_level(R, B, medium).
collect_decision(R, B, low)    :- priority_level(B, low),    distance_level(R, B, far).

% Fuzzy rules: shelf selection
shelf_decision(S, suitable)   :- shelf_fullness_level(S, low).
shelf_decision(S, acceptable) :- shelf_fullness_level(S, medium).
shelf_decision(S, avoid)      :- shelf_fullness_level(S, almost_full).
shelf_decision(S, avoid)      :- shelf_fullness_level(S, full).


% =========================================
% 5. HYBRID ROBOT DECISION
% =========================================

should_collect(R, B) :-
    needs_sorting(B),
    \+ borrowed_by(B, _),
    collect_decision(R, B, high).

good_shelf(S) :-
    is_a(S, shelf),
    shelf_decision(S, Decision),
    Decision \= avoid.

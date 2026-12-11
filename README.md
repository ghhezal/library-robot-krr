# Library Robot — KRR Practical Work N°2

Ontology-based, fuzzy, and symbolic (forward/backward chaining) reasoning system for an autonomous library robot.

## Project Structure

```text
PW2/
├── docs/
│   └── Lab works 2.pdf          # Lab assignment specification
├── ontology/
│   ├── library_ontology.owl     # OWL/XML ontology
│   └── library_ontology.ttl     # Turtle ontology
├── prolog/
│   └── library.pl               # Simple Prolog implementation
├── python/
│   ├── main.py                  # Interactive CLI entry point
│   ├── knowledge_base.py        # Domain facts, predicates, and numeric functions
│   ├── ontology.py              # Class hierarchy, properties, and relations
│   ├── fuzzy.py                 # Membership functions, fuzzy rules, defuzzification
│   ├── chaining.py              # Forward/backward chaining & hybrid reasoning
│   ├── rules.py                 # Robot actions and fuzzy-aware sorting
│   └── data/
│       ├── fuzzy_rules.json     # Fuzzy IF-THEN rules
│       └── production_rules.json# Symbolic production rules
├── .gitignore
└── README.md
```

## Running the Project

### Python
```bash
python python/main.py
```

### Prolog (SWI-Prolog)
```bash
swipl prolog/library.pl
```
Example queries:
```prolog
?- is_a(bookB, item).
?- needs_sorting(B).
?- should_collect(robot1, B).
?- good_shelf(S).
```

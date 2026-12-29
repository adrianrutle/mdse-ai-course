---
name: metamodel-design
description: Use when creating or changing a metamodel (*.mm.json) from requirements. Gives the JSON format, the quality criteria and the lint-fix loop.
---

# Designing a metamodel

## Format

Metamodels live in `models/<name>.mm.json`:

```json
{"name": "Library",
 "enums": {"Genre": ["FICTION", "SCIENCE"]},
 "classes": {
   "Library": {"attributes": {"name": "String"},
               "references": {"books": {"type": "Book", "lower": 0, "upper": -1, "containment": true}}},
   "Book":    {"attributes": {"title": "String", "genre": "Genre"},
               "references": {"author": {"type": "Person", "lower": 1, "upper": 1}}},
   "Person":  {"abstract": false, "super": [], "attributes": {"name": "String"}}}}
```

Primitive types: String, Integer, Real, Boolean. `upper: -1` means many.

## Steps

1. List the nouns of the requirements: candidate classes. List the verbs and "has" phrases: candidate references.
2. Decide for each relation: multiplicity (lower, upper), containment (does the part die with the whole?), direction.
3. Reify relations that carry data (a registration with a shirt number is a class, not an attribute).
4. Factor out common features into an abstract superclass only if at least two classes share them.
5. Do not store derived data (totals, tables, counts) – it belongs in a query or a constraint.
6. Give every class a container, or a single root class that contains the rest.
7. Write the file, then call the `mde-tools` tool `lint_metamodel`. Fix every error. Explain every warning
   you keep.
8. Write one small example model (`models/<name>-example.model.json`) and call `check_conformance`.
   If the example cannot be written, the metamodel is wrong.

## Quality check before you finish

- Every requirement sentence is covered by a class, attribute, reference or a planned constraint.
- Names follow the domain's vocabulary.
- You list the rules that the structure cannot express; they become OCL or Alloy constraints
  (see the skills `ocl-constraints` and `alloy-verification`).

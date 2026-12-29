---
name: alloy-verification
description: Use when rules must be verified for all small models, when OCL cannot express a rule, or when checking that a set of constraints is consistent. Translates a metamodel and its rules to Alloy and reads the analyser's results.
---

# Verifying with Alloy

## Translation

| Metamodel | Alloy |
| --- | --- |
| class C | `sig C { ... }` (abstract class: `abstract sig`) |
| subclass D of C | `sig D extends C {}` |
| reference r [1..1] | `r: one T` |
| reference r [0..1] | `r: lone T` |
| reference r [0..*] / [1..*] | `r: set T` / `r: some T` |
| enumeration E | `abstract sig E {}` + `one sig A, B extends E {}` |
| invariant / requirement | `fact Name { ... }` |
| property that should follow | `assert Name { ... }` + `check Name for ...` |

Integers: add `for ... but 8 Int` if values up to 127 are needed. Keep scopes small (3–6 per sig).

## Steps

1. Write `verification/<name>.als` with sigs for the classes the rules talk about (not all classes).
2. Requirements become facts. Consequences you want to confirm become assertions.
3. First `run {}`: if no instance is found, the facts are **inconsistent** – every check would
   then pass vacuously. Fix this before anything else.
4. For each requirement, add a `run` of the situation it forbids, e.g.
   `run { some m: Match | m.home = m.away }`. It must find **no** instance.
5. `check` each assertion. A counterexample means the facts do not imply it: decide whether the
   facts are missing something or the assertion is wrong.
6. Use the `mde-tools` tool `run_alloy` with the file path and the command name.
7. Report: each command, expected result, actual result, and what you changed.

## Reading results

- run → instance found: the situation is possible. No instance: impossible within the scope.
- check → no counterexample: holds within the scope (not a proof). Counterexample: it fails.

---
name: ocl-constraints
description: Use when a requirement must be stated as an OCL invariant on a metamodel, or when checking a model against invariants. Covers patterns, tool limits and the positive/negative test rule.
---

# Writing and testing OCL invariants

## Rule zero

An invariant is only trusted when it has been evaluated on **one model where it must hold** and
**one model where it must be violated**, with the expected result both times. Create both models.

## Format for the `check_ocl` tool

`context <Class> inv <name>: <boolean expression>`

## Patterns

| Requirement shape | OCL |
| --- | --- |
| Value in range | `self.minute >= 0 and self.minute <= 120` |
| Exactly n | `self.starters->size() = 11` |
| Exactly one with a property | `self.starters->select(p \| <condition>)->size() = 1` (not `exists`!) |
| Unique within | `self.registrations->isUnique(r \| r.shirtNumber)` |
| Two references differ | `self.home.name <> self.away.name` (see limits) |
| Implication | `self.status = ... implies ...` |
| Disjoint sets | `self.starters->forAll(p \| self.bench->excludes(p))` |

## Limits of the `check_ocl` tool (B-OCL)

- `=` and `<>` between objects are not supported: compare a key attribute (`.name`) instead.
- Enum literals (`Position::GK`) are not supported: check that rule with `run_alloy` instead,
  and say so in your answer.
- If the tool returns `error`, the invariant was not checked. Never report it as holding.

## Steps

1. Restate the requirement as "it must never happen that ...".
2. Write the invariant.
3. Build the two test models (copy the example model and change the minimum needed).
4. Run `check_ocl` on both. Expected: holds / VIOLATED.
5. If a result is unexpected, the invariant or the test model is wrong – find out which, fix, rerun.
6. Report a table: requirement · invariant · positive test · negative test · result.

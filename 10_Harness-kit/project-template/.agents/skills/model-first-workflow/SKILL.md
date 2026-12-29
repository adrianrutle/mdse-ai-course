---
name: model-first-workflow
description: Use for any new feature or application in this project. Defines the order requirements -> metamodel -> constraints -> verification -> code -> property tests, and the gates between them.
---

# Model-first workflow

No code is written before the model it depends on has passed its gates.

| Step | Output | Gate (must pass before the next step) |
| --- | --- | --- |
| 1 Requirements | `docs/requirements.md`: numbered sentences | Every sentence is testable or marked as open question |
| 2 Metamodel | `models/*.mm.json` (skill `metamodel-design`) | `lint_metamodel`: 0 errors; example model conforms |
| 3 Constraints | `models/constraints.ocl` (skill `ocl-constraints`) | Each invariant: positive and negative test as expected |
| 4 Verification | `verification/*.als` (skill `alloy-verification`) | Facts consistent; every "forbidden" run finds no instance |
| 5 Code | `src/` generated or written from the metamodel | Code types mirror the metamodel (same names); `python ../mde_tools/cli.py all models/` exits 0 |
| 6 Property tests | `tests/` | Properties from the requirements as tests (invariants, metamorphic relations); all pass |

## Rules

- If a later step reveals a model problem, go back and fix the model first, then regenerate.
- Each gate result goes in `docs/verification-log.md`: date, step, tool, result.
- When you finish, report which gates passed, which failed, and what is still unverified.

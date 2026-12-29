# Project instructions for coding agents

This project is developed **model-first**. Follow the skill `model-first-workflow` for every
feature. Load the relevant skill before you start a step.

## Layout

- `docs/requirements.md` – numbered requirements (the source of truth)
- `models/` – metamodels (`*.mm.json`), example models (`*.model.json`), `constraints.ocl`
- `verification/` – Alloy files
- `src/` – code; `tests/` – tests
- `docs/verification-log.md` – every gate result

## Tools

The MCP server `mde-tools` provides `lint_metamodel`, `check_conformance`, `check_ocl` and
`run_alloy`. Use them; do not judge models by reading them.

## Rules

- Never say a model, constraint or program is correct without a tool result that shows it.
- Never edit a model and the code that depends on it in the same step.
- Keep the scope of Alloy checks small (3–6) so they finish quickly.
- When a tool is missing or fails, stop and say so instead of guessing.

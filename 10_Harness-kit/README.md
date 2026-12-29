# Harness kit – make OpenCode model-aware

Students use **OpenCode** as their coding agent and extend it into an MDE harness: rules, skills,
modelling tools and gates that make the agent create and verify models before it uses them.
Tutorials: `../03_Tutorials/T0`–`T5`.

| Folder | What |
| --- | --- |
| `project-template/` | A model-first project for OpenCode: `opencode.jsonc` (model routes, permissions, MCP), `AGENTS.md`, four skills in `.agents/skills/`, git `hooks/pre-commit` |
| `mde_tools/` | MCP server `mde-tools` + the same checks as a CLI: `lint_metamodel`, `check_conformance`, `check_ocl` (B-OCL), `run_alloy` |
| `examples/` | Football metamodel (`football.mm.json`) and round-1 model with planted rule violations (`round1.model.json`) |
| `experiment/` | Friday's A/B/C experiment: tasks, how to set up the three configs, `count_events.py` for OpenCode's event log |
| `tests/` | Tests of the MDE tools (7) |

## Quick start

```
pip install -r requirements.txt
python -m pytest tests -q                         # 7 passed
cp -r project-template football && cd football    # inside the kit, next to mde_tools/
opencode                                          # then ask: "Which MCP tools and skills do you have?"
```
The paths in `opencode.jsonc` and `hooks/pre-commit` assume the project folder sits next to
`mde_tools/`. Start OpenCode from a terminal where the Python environment with `mcp`, `besser` and
`bocl` is active, so `python ../mde_tools/server.py` finds them.

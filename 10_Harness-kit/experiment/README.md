# The harness experiment – does the MDE harness help?

Same model, same tasks, three harness configurations. Used in T5.

| Config | What OpenCode has | How |
| --- | --- | --- |
| **A – bare** | OpenCode's own tools only | project copy **without** `AGENTS.md`; `mde-tools` server `"disabled": true`; permission rule `skill * deny` |
| **B – tools** | A + the mde-tools MCP server | as A, but the server enabled |
| **C – full** | B + skills + AGENTS.md + pre-commit gate | the project template as it is |

## Setting up the three folders

```
cd 10_Harness-kit
for c in A B C; do
  cp -r project-template exp-$c
  mkdir -p exp-$c/docs exp-$c/models exp-$c/verification
  cp ../04_Case-league/case-description.md exp-$c/docs/requirements.md
  cp ../04_Case-league/starter/league_rules_llm.als exp-$c/verification/
done
rm exp-A/AGENTS.md exp-B/AGENTS.md exp-A/.mde-gate exp-B/.mde-gate
```

Then edit `opencode.jsonc` in each:

- `exp-A`: in `mcp.servers.mde-tools` add `"disabled": true`; in `permissions` add
  `{ "action": "skill", "resource": "*", "effect": "deny" }` as the **last** rule.
- `exp-B`: only the `skill` deny rule.
- `exp-C`: nothing. Its gate is the hook you installed in T4 (it checks `exp-C` because it has a `.mde-gate` file); A and B have no `.mde-gate`, so they are not gated.

All three folders sit next to `mde_tools/`, so the server path `../mde_tools/server.py` works.

## Running a task and keeping the log

Interactively: run the task in OpenCode, then `/export` to save the session as Markdown.

Scripted, with an event log you can count (check `opencode run --help` for your version's flags):

```
cd exp-A
opencode run "$(cat ../experiment/task1.txt)" --format json > ../experiment/runs/A-task1-1.ndjson
```

Count the events:

```
python ../experiment/count_events.py ../experiment/runs/*.ndjson
```

Run each config at least twice per task: local models vary from run to run.

## The tasks

- `task1.txt` – metamodel for requirements 1–10 with an example model
- `task2.txt` – OCL invariants for requirements 4 and 9, each with a positive and a negative test model
- `task3.txt` – find the faults in `league_rules_llm.als`

## What to measure

| Measure | How |
| --- | --- |
| Lint errors left in the metamodel | `python ../mde_tools/cli.py lint models/*.mm.json` in the run's folder |
| Invariants with both tests actually run | tool calls to `check_ocl` in the log, two per invariant |
| Planted faults found | against the teacher's key |
| Tool calls, steps | `count_events.py` |
| False claims (“verified” without a tool result) | read the final answer against the log |

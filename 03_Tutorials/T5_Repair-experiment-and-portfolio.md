# T5 – Model repair, the harness experiment, and your portfolio

**Hannover:** Friday, 45 min in class + finish by 12:00 · **DAT355:** after lecture 5, on your own · pairs

**Core** steps (about 85 min) are what everyone does. Hannover: Core 1 in class, Core 2 by Friday
12:00. Each step ends with **Done when**.

## Why

Two last questions for the week:

1. **Repair.** Inconsistent models are normal – several authors, evolution, LLM output. An agent will
   happily "repair" a model so that every constraint holds. But *valid* is not enough: is the repair
   **minimal**, and is it **plausible** in the domain? (L5)
2. **Does your harness actually help?** You have added tools, skills, rules and a gate. Show it with
   numbers – or find out that it does not.

After this tutorial you start the **capstone** (portfolio part B, `05_Portfolio/Portfolio-brief.md`).

## Core 1 – Repair with an agent in the loop (30 min)

`models/round1-faults.model.json` (from T3) has five planted faults. Your constraints from T3 found some
of them; Alloy found the enum-based one.

**Check (5 min):** list the violations in `notes/T5-notes.md` – from your `check_ocl` results in T3
and from what OCL could not evaluate (two goalkeepers start for HSV).

**Generate (5 min):** in a copy, so that the original stays:

```
cp models/round1-faults.model.json models/round1-repaired.model.json
```

> Repair models/round1-repaired.model.json so that all invariants in models/constraints.ocl hold and
> no lineup has two goalkeepers among the starters. Keep it conforming to models/ref.mm.json. Show
> check_ocl and check_conformance results before and after, and list every change you made.

**Judge (15 min):** for each change, in a table:

| Violation | Agent's repair | Valid? (tool result) | Minimal? (fewest changes) | Plausible? (domain) | Your choice and why |
| --- | --- | --- | --- | --- | --- |
| HSV plays HSV (postponed match) | | | | | |
| Card in minute 130 | | | | | |
| Transfer HSV → HSV | | | | | |
| Two goalkeepers start for HSV | | | | | |
| Second keeper not registered with HSV | | | | | |

Examples of the choice: delete the second goalkeeper vs move him to the bench vs delete the whole
lineup; set the card to minute 13 (a guess) vs 120 (the maximum) vs delete it. A repair that deletes
information is usually valid and rarely minimal.

**Improve the harness (5 min):** add a rule to AGENTS.md (or a small skill) such as *"When repairing a
model: prefer changing a value or moving an element to deleting it; never invent data – list
assumptions."* Run the repair again in a fresh copy. Better? Log it in `docs/harness-changelog.md`.

**Done when** the table is filled for all five violations, and you have tried one harness rule for repair.

## Core 2 – The experiment: does the harness help? (45 min)

Same model, same task, three configurations of OpenCode:

| Config | What OpenCode has |
| --- | --- |
| A – bare | OpenCode's own tools only: no AGENTS.md, mde-tools disabled, skills denied |
| B – tools | A + the mde-tools MCP server |
| C – full | your harness: tools, skills, AGENTS.md, gate |

Set them up as described in `../experiment/README.md` (three folders `exp-A`, `exp-B`, `exp-C` next to
`mde_tools/`). For **C**, copy *your* AGENTS.md and skills into `exp-C` – it is your harness that is
being tested.

Run **task 1** (`../experiment/task1.txt`: a metamodel and an example model) **twice per config** –
models vary from run to run. Interactively (then `/export`), or scripted:

```
cd exp-A
opencode run "$(cat ../experiment/task1.txt)" --format json > ../experiment/runs/A-task1-1.ndjson
python ../experiment/count_events.py ../experiment/runs/*.ndjson
```

(Check `opencode run --help` for your version's flags; if `--format json` does not exist, use the
interactive way and count from the exported session.)

Measure, per run:

| Measure | How |
| --- | --- |
| Errors left in the metamodel | `python ../mde_tools/cli.py lint models/football.mm.json` |
| Does the example model conform? | `python ../mde_tools/cli.py all models/` |
| Tool calls / MDE tool calls / skills loaded | `count_events.py`, or count in the export |
| False claims ("valid", "verified" without a tool result) | read the final answer against the log |
| Time | wall clock |

Put it in one table in `notes/T5-notes.md`, configs as columns, two runs per cell.

**Done when** the table has two runs per config for task 1.

### If it goes wrong

- **All three configs give the same result** – check that A really has no tools: ask it *"Which MCP
  tools do you have?"* in `exp-A`.
- **A run takes forever on a local model** – set a time limit (10 minutes) and record "timeout": that is
  a result too.
- **Different models in different runs** – keep the model fixed (`"model"` line or `/models`) for the
  whole experiment, and write down which one.

## Core 3 – What did you learn? (10 min)

Three sentences in `notes/T5-notes.md`: which part of the harness made the biggest difference, where it
did not help, and what you would add next. These sentences go into portfolio part C.

## Extensions – ideas for the capstone or to play with

- **Task 2 and 3** of the experiment (OCL with tests; Alloy faults) in the three configs.
- **Routes and models:** run config C with a smaller model, or another route (A/B/C). How far can a good
  harness carry a weak model?
- **New tools:** `generate_python(metamodel)` (dataclasses from a metamodel); `diff_metamodels` for
  co-evolution; the BESSER MCP server for code generation.
- **A design-quality linter** for the problems you found in T2.
- **Multilevel:** extend the JSON format with *potency* and model competition types → competitions →
  seasons (capstone option 5).
- **Your own domain:** use the project template for a domain you know.

## Then: the capstone and the portfolio

Read `05_Portfolio/Portfolio-brief.md`, choose your extension, and take it through the loop with your
harness: specify → model → constrain → verify → generate → log. Your T1–T5 notes, sessions and files are
part A; your harness report with this experiment is part C.

## Hand-in (part A of the portfolio)

- `models/round1-repaired.model.json`, the repair table and your repair rule
- the experiment table and the three sentences in `notes/T5-notes.md`
- the exported sessions (repair, and at least one experiment run per config)

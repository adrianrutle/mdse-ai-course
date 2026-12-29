# Final portfolio – MDE with AI assistants

**Compulsory.** The portfolio sums up what you have learned in the five lectures and the five
tutorials (T1–T5). You build most of it while you work through the tutorials; the last part is a
small extension of the case that you take through the whole loop on your own.

| | DAT355 (HVL) | Hannover (FHDW) |
| --- | --- | --- |
| Who | Parts A–C in pairs, part D on your own | Parts A–C in groups of four, part D on your own |
| Deadline | One week after lecture 5 (date on Canvas) | Friday 19 February, 09:00 |
| Then | **1-1 session with the teacher** (20 min per student) | **Demo** Friday block 2 (6 min + 4 min questions per group) |
| Result | Approved / not approved | Graded, see `06_Assessment/Assessment-criteria.md` |

## What the portfolio shows

That you can model a domain precisely, state and test its rules, verify them with a tool, check
generated software against properties, and make an AI agent do all of this **with evidence** – and
that you can explain every part yourself.

## What you hand in

One folder (a Git repository or a zip) – your `football/` project from the tutorials – with a
`README.md` at the top that is the **evidence index** (template at the end of this page).

### Part A – Tutorial evidence (T1–T5)

The core hand-ins of every tutorial, in the project folder:

| Tutorial | Evidence |
| --- | --- |
| T1 | `opencode.jsonc` with your permission rules; your AGENTS.md rule; skill `requirements-check`; `notes/T1-notes.md` (loop table); two exported sessions |
| T2 | Your own metamodel sketch and the agent's `models/football.mm.json` (lint clean) with an example model; comparison table; list of design problems no tool caught; exported session |
| T3 | `models/constraints.ocl` with a positive and a negative test model per invariant and the result table; `verification/rules.als`; fault table for `league_rules_llm.als`; exported sessions |
| T4 | Skill `property-tests`; the table code in `src/` with property tests in `tests/`; `docs/verification-log.md`; harness changelog; exported sessions |
| T5 | Repair table for `round1.model.json`; the experiment table (configs A/B/C); exported session(s) |

**Rule for all evidence:** a claim such as "the constraint is tested" or "the agent verified X" counts
only if a tool result shows it – in an exported session, in the verification log, or by running the
file again.

### Part B – Capstone: one extension, the whole loop

Choose **one** extension of the case (or propose your own to the teacher):

1. **Cup competitions** – knockout rounds, extra time and penalties, ties over two legs
2. **Transfers over time** – contracts with start and end dates, transfer windows, loans
3. **Disciplinary rules** – yellow-card accumulation and suspensions over matches
4. **Referee teams and VAR** – several officials, neutrality rules, overturned decisions
5. **Multilevel** – competition types, competitions and seasons as three levels (potency)

Take it through the loop with your harness. You decide what the agent does and what you do yourself;
the evidence must show the result was checked.

| Step | What you show | Minimum |
| --- | --- | --- |
| Specify | `docs/extension.md`: the new requirements, numbered, in your own words | 5–10 testable sentences |
| Model | Extended metamodel, lint clean, an example model that conforms | Design decisions with reasons (3) |
| Constrain | New OCL invariants (or Alloy facts where OCL cannot) | 3, each with a positive and a negative test |
| Verify | Alloy for the new rules | Consistency run, 1 property checked, 1 fault found and fixed (yours or the agent's) |
| Generate | One generated artefact (code, transformation or app) | 3 properties as executable tests, run |
| Log | `docs/verification-log.md` continued | Every gate result |

### Part C – Your harness (1–2 pages, `docs/harness.md`)

1. **What your harness is:** model route(s), permissions, AGENTS.md rules, skills, MCP tools, gate –
   one line each on why it is there.
2. **Harness changelog:** every time the agent slipped (claimed without checking, skipped a gate,
   used the wrong tool), what you changed and whether it helped. At least four entries.
3. **Experiment (from T5):** the A/B/C table with at least two runs per cell for one task, and three
   sentences on what it shows.

### Part D – Learning reflection (on your own, max 2 pages, `docs/reflection-<name>.md`)

For each learning outcome below, write two or three sentences: what you can do now, and **where in
the portfolio the evidence is** (file and line, or session). Then one paragraph: where did the AI
save you time, where was it wrong, and how did you (or the harness) find out?

| # | Learning outcome |
| --- | --- |
| 1 | Explain models, metamodels, constraints, instances and conformance |
| 2 | Design a metamodel from a requirements text, and judge one produced by an LLM |
| 3 | Formalise requirements as constraints and test them with valid and invalid instances |
| 4 | Find faults in a specification with an analyser, and explain them by counterexamples |
| 5 | Specify properties a generator must satisfy, and check generated code against them |
| 6 | Set up an AI coding agent with a model route and extend its harness (tools, skills, gates) so that it creates and verifies models before using them |

End with an **AI-use statement**: which models and routes you used, for what, and what you wrote
yourself.

## Evidence index – template for `README.md`

```markdown
# Portfolio – <names>

Model route(s): <A local model / B cloud – which models>
Capstone extension: <number and name>

| Part | What | Where |
| --- | --- | --- |
| A-T1 | Permission rules, AGENTS.md rule, skill | opencode.jsonc, AGENTS.md, .agents/skills/requirements-check/ |
| A-T1 | Loop table, sessions | notes/T1-notes.md, notes/session-*.md |
| A-T2 | ... | ... |
| B | Extension requirements | docs/extension.md |
| B | Metamodel, example | models/<...>.mm.json, models/<...>.model.json |
| ... | ... | ... |
| C | Harness report | docs/harness.md |
| D | Reflections | docs/reflection-<name>.md |

How to re-run all checks:  python ../mde_tools/cli.py all models/  (and: python -m pytest tests)
```

## How it is assessed

- **DAT355:** approved when all four parts are present, the evidence is tool-based, and in the 1-1
  session you can explain any artefact (also the ones your partner made) and answer the concept
  questions at an adequate level. Not approved: one resubmission and a new session.
- **Hannover:** graded with the criteria in `06_Assessment/Assessment-criteria.md`; the demo shows
  part B and C, and every group member must be able to explain every artefact.

## Help

- Each tutorial has "If it goes wrong" boxes; the course kit's README lists the tool commands.
- Stuck on a model route: try the next one (A → B → C).
- Questions about the extension: ask in the lecture break or on the course channel.

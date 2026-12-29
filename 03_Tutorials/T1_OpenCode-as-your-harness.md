# T1 – OpenCode as your harness

**Hannover:** Monday, lab block (90 min) · **DAT355:** after lecture 1, on your own · pairs · at your own pace

**Core** steps (about 80 min) are what everyone does. **Extensions** are for pairs who want more.
Each step ends with **Done when** – check it, then go on without waiting for others.

## Why

An AI coding agent is **a model plus a harness**. The model only produces text. The harness – the
loop that runs tools, the permissions, the project rules, the skills – decides what the agent can do
and how well it does it. In this tutorial you look inside a real harness, OpenCode, and start shaping it.
In T2–T5 you make it model-aware.

![Ways to get a model](img/model-routes.png)

Before you start: T0 is done – OpenCode runs and talks to a model on your route (A or B).

## Core 1 – Set up the course project (10 min)

```
cd 10_Harness-kit
cp -r project-template football
cd football
mkdir -p docs notes models verification
cp ../../04_Case-league/case-description.md docs/requirements.md
git add -A . && git commit -m "T1: project created" && git push
```

`football/` is your project for the rest of the course. It lives in your fork: commit and push it
whenever you finish a step (`git add -A . && git commit -m "…" && git push`, from `football/`).

Open `opencode.jsonc`. Keep the `"model"` line for **your** route and comment out the others.

Start OpenCode from this folder, in a terminal where the kit's Python environment is active:
```
source ../.venv/bin/activate
opencode
```

**Done when** OpenCode starts in `football/` and the status line shows your model.

## Core 2 – Watch the loop (15 min)

Ask:
> How many requirements are there in docs/requirements.md, and which ones mention a lineup?

Watch what happens on screen. For each step, write down in your notes:

| Step | What the model asked for (tool + arguments) | What came back | Who decided to run it |
| --- | --- | --- | --- |
| 1 | | | |

Then save the session: type `/export` (Markdown) and keep the file in `notes/`.

**Questions** (write short answers in `T1-notes.md`):
1. Which tools did the model use? Did it read the file, or guess?
2. Where did OpenCode ask for your permission, and where not? Why?
3. Find the lecture's loop – call model, run tool, send result back – in your export.

**Done when** you have the table and the exported session.

## Core 3 – Permissions are harness rules (15 min)

Open the `permissions` list in `opencode.jsonc`. Rules are checked in order, the **last** matching
rule wins, and if nothing matches OpenCode asks.

```jsonc
"permissions": [
  { "action": "shell", "resource": "*", "effect": "ask" },
  { "action": "shell", "resource": "python ../mde_tools/cli.py *", "effect": "allow" },
  { "action": "shell", "resource": "git status *", "effect": "allow" },
  { "action": "shell", "resource": "git push *", "effect": "deny" },
  { "action": "skill", "resource": "*", "effect": "allow" }
]
```

1. Add a rule that lets the agent run `ls` and `cat` without asking.
2. Add a rule that **denies** deleting files (`rm *`).
3. Restart OpenCode and ask it to *“delete docs/requirements.md”*. What happens?

**Done when** the delete is refused by your rule, and `ls` runs without a question.

## Core 4 – Project rules: AGENTS.md (15 min)

OpenCode reads `AGENTS.md` and puts it in every prompt. The template's AGENTS.md already says the
project is model-first and that nothing is "correct" without a tool result.

1. Read it. Which of its rules can you see the agent follow in your Core 2 session?
2. Add one rule of your own at the end: *“Answer in Spanish.”* Restart and ask a question. Then
   remove the rule again.
3. Add a rule that matters: *“When you change a file under models/, run
   `python ../mde_tools/cli.py all models/` and report the result.”*

**Done when** you have seen a rule in AGENTS.md change the agent's behaviour.

## Core 5 – Your first skill (20 min)

A **skill** is a folder with a `SKILL.md`: a short *description* (always visible to the model) and
instructions (loaded only when the model decides it needs them). Look at
`.agents/skills/metamodel-design/SKILL.md`.

Write a small skill of your own, `.agents/skills/requirements-check/SKILL.md`:

```markdown
---
name: requirements-check
description: Use when asked whether a requirement is clear and testable. Gives a checklist and an output table.
---

# Checking a requirement

1. Read the requirement in docs/requirements.md.
2. For each sentence, decide: testable (a tool or a test could decide it) or not.
3. For untestable ones, name the missing information (who, what, when, how many).
4. Answer with a table: sentence · testable? · what is missing · suggested rewrite.
```

Ask: *“Are requirements 8 and 10 clear and testable?”* Did OpenCode load your skill? (You see a
`skill` tool call.) If not, improve the **description** – it is the only part the model sees before
it decides.

**Done when** OpenCode loads your skill by itself and answers with the table.

## Core 6 – Save the evidence (5 min)

Export the session (`/export`). From now on, every claim like *“the agent verified X”* must be visible
as a tool call in an exported session.

## Extension A – Compare two routes or two models (20 min)

Run Core 2's question with another model (`/models`) or another route. Same harness, different
model: what changes – steps, correctness, speed?

## Extension B – See the loop (20 min)

Export your Core 2 session (`/export`) and mark each turn of the loop in it: model reply → tool
call → tool result → next model reply. How many turns did the agent need, and where did a tool
result change what the model did next?

## Extension C – A command (15 min)

OpenCode supports custom commands. Find in the docs how to add one, and make `/check-models` run
`python ../mde_tools/cli.py all models/`.

## Bridge to T2 – your own metamodel sketch (20 min, without AI)

In T2 the agent designs a metamodel for the case. To judge it, you need your own first.
On paper, or in any drawing tool, sketch a metamodel for requirements 1–10 in `docs/requirements.md`:
classes, attributes, references with multiplicities, which references are containment, and the
enumerations. **Do not use AI for this.** Take a photo and save it as `notes/my-metamodel.jpg` (or
`.png`).

Questions to decide yourself: is a registration a class or an attribute? Where does a lineup belong?
How do you tell a league from a cup?

## Hand-in

- `football/` with your `opencode.jsonc` changes, your AGENTS.md rule and your skill
- the exported sessions from Core 2 and Core 5
- `T1-notes.md`: the table and answers from Core 2, and two sentences: *which part of the harness
  made the biggest difference in this tutorial?*
- `notes/my-metamodel.jpg` (bridge to T2)

All of this is part A of your final portfolio (`05_Portfolio/Portfolio-brief.md`) – keep it in the
project folder, committed and pushed to your fork.

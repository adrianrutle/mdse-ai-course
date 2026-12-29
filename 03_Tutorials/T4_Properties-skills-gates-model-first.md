# T4 – Properties, skills, gates and model-first development

**Hannover:** Thursday, lab block (90 min) · **DAT355:** after lecture 4, on your own · pairs · at your own pace

**Core** steps (about 85 min) are what everyone does. **Extensions** are for pairs who want more.
Each step ends with **Done when** – check it, then go on without waiting for others.

## Why

One prompt gives you a league-table generator. Should you trust it? Reading every line is not the
answer; **properties** are (L4): statements that must hold for *every* input – sums that must add up,
changes to the input whose effect you know – checked by tests on many inputs.

And you should not have to tell the agent all of this every time. In this tutorial you turn what you did by hand
in T2 and T3 into a **harness** that makes the agent do it by itself:

| Harness part | Kind | What it does |
| --- | --- | --- |
| AGENTS.md | guide | what always applies in this project |
| Skills | guide | *how* to do a step, loaded when needed |
| Tool descriptions | guide | *when* and *how* to use a tool |
| MCP tools, tests | sensor | check after the agent acts |
| Git hook (gate) | sensor + stop | blocks a commit while the models are broken |
| Permissions | enforcement | what the agent may do at all |

**Key idea:** every time the agent slips, add a guide or a sensor – not a longer prompt. Keep a
**harness changelog** from now on; it goes into your portfolio (part C).

Before you start: T3 is done. Create `docs/harness-changelog.md` with one line per change:
*date · what the agent did wrong · what you changed in the harness · did it help?*

## Core 1 – Properties first, without AI (15 min)

The agent will write a **table generator** (requirement 12: 3 points for a win, 1 for a draw; rank by
points, then goal difference, then goals scored). Before it does, write in `notes/T4-notes.md` at
least **five properties** any correct table generator must satisfy:

| # | Property | Kind |
| --- | --- | --- |
| P1 | The goal differences of all clubs sum to 0 | invariant |
| P2 | Adding a POSTPONED match changes nothing | metamorphic |
| P3 | … | |

Kinds: **invariant** (true for every output – sums, counts, ranges), **metamorphic** (a change to the
input whose effect on the output you know – swap, add, rename), **example** (one input, known
output). Aim for at least two invariants and two metamorphic relations. Hints: what do the points of
all clubs add up to? What happens if you swap home and away *and* the score? Which matches count?

**Done when** you have five properties, at least two of them metamorphic.

## Core 2 – A skill for property tests (15 min)

Open `.agents/skills/` and read `model-first-workflow/SKILL.md`: a table of steps, each with a gate.
Only the `description` is visible to the model at the start; OpenCode loads the rest when the model
calls the `skill` tool.

Write `.agents/skills/property-tests/SKILL.md`:

```markdown
---
name: property-tests
description: Use when writing tests for generated or hand-written code that implements a requirement. Turns the requirement into invariants and metamorphic relations, tested on many generated inputs.
---

# Property tests from requirements

1. List the properties first (in the test file's docstring): invariants (sums, counts, ranges) and
   metamorphic relations (a change to the input with a known effect on the output).
2. Write an input generator: small random models with a fixed seed, several sizes (e.g. 4, 5, 6 clubs),
   including edge cases (postponed matches, draws, 0–0).
3. One test function per property, named after it. No expected outputs copied from the code.
4. Run `python -m pytest tests -q` and report pass/fail per property.
5. For each failing property: the smallest input that fails, the wrong output, the cause.
```

Test it: *"Which skills do you have? When would you use property-tests?"* Then, in a later step, check
that it is loaded **without** you naming it (a `skill` tool call in the session).

**Done when** OpenCode lists your skill and describes when to use it.

## Core 3 – A gate (10 min)

The hook in `hooks/pre-commit` runs the model checks before every commit and stops the commit if they
fail – also when the agent makes the commit.

You already commit to your fork (T1). Install the hook in your clone of the fork – from `football/`:

```
git add -A . && git commit -m "Before T4"
cp hooks/pre-commit "$(git rev-parse --git-path hooks)/pre-commit"
chmod +x "$(git rev-parse --git-path hooks)/pre-commit"
```

The hook checks every project next to `mde_tools/` that has a file `.mde-gate` (your project got one
from the template). Do **not** run `git init` inside `football/` – it is already part of your fork.

Break a model (an unknown type in `models/football.mm.json`) and try to commit:

```
git commit -am "broken"
# pre-commit: checking football/models
# football.mm.json: 1 error(s), 0 warning(s)
# pre-commit: model checks failed – fix the models before committing.
```

Undo the break (`git checkout models/football.mm.json`).

**Done when** you have seen the hook block a commit.

### If it goes wrong

- **`Please tell me who you are`** – `git config user.name "…"` and `git config user.email "…"`.
- **The hook does not run** – check `ls -l "$(git rev-parse --git-path hooks)/pre-commit"` (must be executable), and that `football/.mde-gate` exists.
- **`python: command not found` or `ModuleNotFoundError` in the hook** – commit from a terminal where the kit's environment is active (`source ../.venv/bin/activate`).
- **The hook fails on files from T3's tests** – `cli.py all` only checks the top level of `models/`; test
  models in `models/tests/` are not included. Fine.

## Core 4 – Model-first: the table generator (30 min)

Prompt:

> Follow the model-first-workflow skill. Build a league-table generator in src/table.py with the
> function compute_table(model: dict) -> list[dict]. The model uses models/ref.mm.json; the function
> reads only Club objects (id, name) and Match objects (home, away, homeGoals, awayGoals, status).
> Each row: club, played, won, drawn, lost, gf, ga, gd, points – sorted by requirement 12. Write
> property tests in tests/test_table_properties.py. Pass every gate, commit, and log the gate results
> in docs/verification-log.md.

While it works, watch for slips: code before the model is checked? "Tests pass" without running them?
A commit that the hook blocked, and what it did next?

Then **add your own properties** from Core 1 as tests – the agent's tests are not yours. Start from
this skeleton (`tests/test_my_properties.py`):

```python
import itertools, random
from src.table import compute_table

def model(clubs, matches):
    objs = [{"id": c, "class": "Club", "name": c} for c in clubs]
    for i, (h, a, hg, ag, st) in enumerate(matches):
        objs.append({"id": f"m{i}", "class": "Match", "home": h, "away": a,
                     "homeGoals": hg, "awayGoals": ag, "status": st, "round": i + 1})
    return {"metamodel": "FootballCompetition", "objects": objs}

def season(n, seed):
    rnd = random.Random(seed)
    clubs = [f"C{i}" for i in range(n)]
    status = ["FINISHED"] * 4 + ["POSTPONED", "SCHEDULED"]
    ms = [(h, a, rnd.randint(0, 4), rnd.randint(0, 4), rnd.choice(status))
          for h, a in itertools.permutations(clubs, 2)]
    return clubs, ms

def test_P1_goal_differences_sum_to_zero():
    for n in (4, 5, 6):
        clubs, ms = season(n, seed=n)
        assert sum(r["gd"] for r in compute_table(model(clubs, ms))) == 0

def test_P2_postponed_match_changes_nothing():
    clubs, ms = season(4, seed=1)
    before = compute_table(model(clubs, ms))
    after = compute_table(model(clubs, ms + [("C0", "C1", 5, 0, "POSTPONED")]))
    assert before == after
```

Run everything from `football/`:

```
python -m pytest tests -q
```

**Judge:** in `notes/T4-notes.md`, a table: property · kind · result · (if it fails) smallest input,
wrong output, cause. Which of your properties did the agent's tests miss? For one property that
passes: why do you trust it?

**Done when** at least five of your properties run as tests on at least three league sizes, every
failure is explained (and fixed, by you or the agent), and `docs/verification-log.md` shows the gates.

### If it goes wrong

- **`ModuleNotFoundError: src`** – run `python -m pytest` from `football/` (not plain `pytest`), so the
  project folder is on the import path.
- **The agent writes code before checking the model** – that is a harness problem, not only a model
  problem. Make the skill or AGENTS.md stricter (Core 5), and run again.
- **Typical bugs to look for:** postponed or scheduled matches counted as 0–0 draws; ties broken by
  name without saying so; points for a draw given only to the home team.

## Core 5 – Fix the harness, not the prompt (15 min)

Look at the session from Core 4. For every slip, change the **harness**, not your prompt:

| Slip | Harness change (examples) |
| --- | --- |
| Claimed "tests pass" without running them | AGENTS.md: *"Report test results only from a pytest run in this session."* |
| Wrote code before the model gates | Stricter wording in `model-first-workflow`; or a permission rule that asks before edits in `src/` |
| Did not load your skill | A sharper `description` |
| Ignored a tool | A clearer tool docstring |

Make at least two changes, run the Core 4 prompt again in a fresh session, and export both sessions.
Log each change in `docs/harness-changelog.md`: did it help?

**Done when** the changelog has at least two entries with "helped / did not help" and both sessions are exported.

## Extension A – Permissions as a gate (15 min)

Add rules so that OpenCode must **ask** before editing anything under `src/`, but may edit `models/`
freely (last matching rule wins):

```jsonc
{ "action": "edit", "resource": "src/*",    "effect": "ask" },
{ "action": "edit", "resource": "models/*", "effect": "allow" }
```

Does it change how the agent works?

## Extension B – The fixture generator (30 min)

Ask for `src/fixtures.py`: `make_fixtures(clubs) -> list of (round, home, away)` for a double
round-robin (requirements 6–7). Write properties first: no club plays itself; with *n* clubs (even)
2(n−1) rounds and n(n−1) matches; every ordered pair exactly once; each club once per round; odd *n*:
one bye per round, equal byes for all. Test with 4, 5 and 6 clubs. (These are your Alloy facts from T3,
now as tests.)

## Extension C – A plugin (45 min, advanced)

OpenCode plugins are TypeScript files in `.opencode/plugins/`. Find the plugin guide in the OpenCode
docs and write one that runs `python ../mde_tools/cli.py all models/` after every edit of a
`*.mm.json` file and shows the result to the agent.

## Extension D – Template vs LLM generator (20 min)

Ask the agent for a *template-based* generator: Python dataclasses generated from `models/ref.mm.json`
by a small script (same input → same output, every time). Run it twice, and ask the agent twice for
the same classes directly. Compare: determinism, traceability to the metamodel, effort when the
metamodel changes (L4).

## Hand-in (part A of the portfolio)

- `.agents/skills/property-tests/SKILL.md`
- `src/table.py`, `tests/test_table_properties.py` (agent) and `tests/test_my_properties.py` (yours), all passing
- `docs/verification-log.md`, `docs/harness-changelog.md`
- `notes/T4-notes.md`: your properties, the result table, what the agent's tests missed
- both exported sessions

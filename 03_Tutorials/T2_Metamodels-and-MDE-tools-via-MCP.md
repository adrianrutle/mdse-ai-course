# T2 – Metamodels and modelling tools via MCP

**Hannover:** Tuesday, lab block (90 min) · **DAT355:** after lecture 2, on your own · pairs · at your own pace

**Core** steps (about 85 min) are what everyone does. **Extensions** are for pairs who want more.
Each step ends with **Done when** – check it, then go on without waiting for others.

## Why

Yesterday the agent read files and ran commands. Today it designs a **metamodel** for the case – and
you decide whether it is any good. Two things make that possible:

1. **Tools that check models** (the *sensors* of your harness): a linter for metamodels and a
   conformance check for models. The agent gets them through **MCP**, the standard way to plug tools
   into an agent.
2. **Your own design** from the bridge step of T1. Tools find *errors*; they do not find a *bad
   design*. For that you need a second opinion – yours.

The loop of the week, for the first time in full: **specify** (your sketch) → **generate** (the
agent's metamodel) → **check** (tools and quality criteria) → **justify** (your decisions).

Before you start: T1 is done, and `notes/my-metamodel.jpg` (your sketch, made without AI) is in your
project. No sketch yet? Make it now – 20 minutes, then continue.

## Core 1 – Models as JSON (10 min)

Agents read and write text, and tools can check text. So in this course a metamodel is a JSON file;
diagrams are views for people. Open `../examples/football.mm.json` and find:

```json
"Club": {
  "attributes": { "name": "String", "city": "String" },
  "references": {
    "ground":        { "type": "Stadium",      "lower": 1, "upper": 1 },
    "registrations": { "type": "Registration", "lower": 0, "upper": -1, "containment": true }
  }
}
```

- `upper: -1` means *many* (`*`); `containment: true` means the club *owns* its registrations.
- Inheritance: `"super": ["MatchEvent"]`; abstract classes: `"abstract": true`.
- Enumerations at the top: `"enums": { "Position": ["GK", "DF", "MF", "FW"], ... }`.

A model is a list of objects; a reference holds an id or a list of ids
(`../examples/round1.model.json`):

```json
{ "id": "h96", "class": "Club", "name": "Hannover 96", "city": "Hannover",
  "ground": "st_h96", "registrations": ["h96_r1", "h96_r2"] }
```

**Do it:** write two classes from your own sketch (for example `Stadium` and `Club`) in
`models/sketch.mm.json`, by hand. Start from this skeleton:

```json
{
  "name": "MySketch",
  "enums": {},
  "classes": {
    "Stadium": { "attributes": { "name": "String", "capacity": "Integer" } }
  }
}
```

**Done when** `models/sketch.mm.json` has at least two classes and one reference.

## Core 2 – The checks by hand (15 min)

Run the checks yourself first, so you know what the agent will see. From `football/`:

```
python ../mde_tools/cli.py lint  models/sketch.mm.json
python ../mde_tools/cli.py lint  ../examples/football.mm.json
python ../mde_tools/cli.py check ../examples/football.mm.json ../examples/round1.model.json
```

The reference files give `0 error(s), 0 warning(s)`. Now break things on purpose – these are exactly
the mistakes LLMs make. Copy the example first (`cp ../examples/football.mm.json models/broken.mm.json`)
and edit the copy:

| Break this | Expected message |
| --- | --- |
| `"super": ["Club"]` on Club | `[error] Club: cyclic inheritance` |
| an attribute `"founded": "Date"` | `[error] Club.founded: attribute type 'Date' is not a primitive or enumeration` |
| `"upper": 0` on `Match.home` | `[error] Match.home: invalid multiplicity [1..0]` |

Then a model (`cp ../examples/round1.model.json models/broken.model.json`): add a twelfth starter
with an id that does not exist, and an object of the abstract class `Competition`:

```
[error] lu_h96.starters: dangling reference to 'p_ghost'
[error] lu_h96.starters: 12 target(s), multiplicity is [0..11]
[error] x1: class 'Competition' is abstract and cannot be instantiated
```

Delete the two broken files afterwards (`models/` should only hold real models).

**Done when** you have seen at least three different error messages and know what each means.

### If it goes wrong

- **`No such file`** – you are not in `football/`, or the kit is not next to it (`ls ../mde_tools`).
- **`ModuleNotFoundError`** – the kit's Python environment is not active: `source ../.venv/bin/activate`.

## Core 3 – The same checks as MCP tools (10 min)

Open `../mde_tools/server.py`. Each tool is a Python function with a decorator, and its
**docstring is the tool's documentation for the model** – it decides when and how the agent uses it:

```python
@mcp.tool()
def lint_metamodel(metamodel_path: str) -> str:
    """Check a JSON metamodel for errors (unknown types, bad multiplicities, inheritance cycles, ...)
    Run this after every change to a metamodel and fix all errors before writing models or code."""
    return mde_core.summary(mde_core.lint_metamodel(metamodel_path))
```

Your `opencode.jsonc` already starts the server:

```jsonc
"mcp": { "servers": { "mde-tools": { "type": "local", "command": ["python", "../mde_tools/server.py"] } } }
```

Start OpenCode in `football/` (environment active) and ask:

> Which MCP tools do you have? List their exact names. Then lint models/sketch.mm.json.

**Done when** OpenCode lists `mde-tools_lint_metamodel`, `mde-tools_check_conformance`,
`mde-tools_check_ocl`, `mde-tools_run_alloy`, and you see a `lint_metamodel` call in the session.

### If it goes wrong

- **No mde-tools at all** – OpenCode was started outside `football/` or without the environment. Quit,
  `source ../.venv/bin/activate`, start again.
- **The model says it has the tools but never calls them** – small local models sometimes do this.
  Say *"call the tool mde-tools_lint_metamodel"* explicitly, and note it for T4: a guide is missing.

## Core 4 – Let the agent model (25 min)

Prompt:

> Read docs/requirements.md. Create a metamodel for requirements 1–10 in models/football.mm.json,
> using the same JSON format as models/sketch.mm.json. Lint it and fix all errors. Then write an example
> model in models/round1.model.json for the match "Hannover 96 – Hamburger SV, 2–1, round 1"
> with both lineups and at least one goal, and check that it conforms.

Watch the session. In `notes/T2-notes.md`, write down:

- How many times did it call `lint_metamodel` and `check_conformance`?
- Did it fix the errors, or only report them? Did it claim "valid" before a tool said so?

Then check it yourself – do not trust the agent's summary:

```
python ../mde_tools/cli.py all models/
```

Export the session (`/export`) to `notes/`.

**Done when** `cli.py all models/` exits without errors on the agent's files, and the session is exported.

### If it goes wrong

- **The agent stops halfway** (common with small local models): continue with *"go on"*, or give the
  task in two parts – metamodel first, model second.
- **Lineups with eleven made-up players take forever** – allow it to use five players per side and
  say so in your notes; conformance will then fail on the multiplicity if the metamodel demands
  eleven. That is a *good* finding: write it down.

## Core 5 – Yours, the agent's, and the critic's job (20 min)

The tools say the agent's metamodel has no **errors**. Is it a **good** metamodel? Compare it with
your sketch, using the quality criteria from L1. In `notes/T2-notes.md`:

| Criterion | Your sketch | Agent's metamodel |
| --- | --- | --- |
| Completeness – every requirement 1–10 has a place | | |
| Faithfulness – nothing the text does not say | | |
| Reification – relations with data are classes (e.g. registration) | | |
| Minimality – no duplicates, no derived data stored (points, wins) | | |
| Containment – who owns whom; can a match be deleted cleanly? | | |

Look especially for the classic LLM choices: a `club` reference and `shirtNumber` directly on Player
(where did the registration go?); home and away as a list of two clubs; lineups without the club; a
`points` attribute on Club.

Then **justify**: write down **three design decisions** for the metamodel you would keep, each with a
reason from the requirements (*"Registration is a class, because the shirt number belongs to the
player–club relation (req. 4)"*). If the agent's version gets one wrong, fix it – yourself or by
telling the agent exactly what to change – and run `cli.py all models/` again.

**Done when** the table is filled, three decisions are written, and `cli.py all models/` still passes.

## Core 6 – Save the evidence (5 min)

Export the session again if you changed the metamodel with the agent. List in `notes/T2-notes.md`
**three design problems no tool caught**, each with one sentence: *what kind of check could catch it?*

## Extension A – Tool descriptions are prompts (15 min)

Make the docstring of `lint_metamodel` vague (`"""Checks a file."""`), restart OpenCode and give the
Core 4 prompt again in a fresh copy of the project. Does the agent still lint at the right time? Put
the good docstring back. One sentence in your notes: what does this tell you about writing tools for
agents?

## Extension B – A new check (30 min)

Turn one of your design problems into a warning. In `../mde_tools/mde_core.py`, inside
`lint_metamodel`, before `return out`:

```python
    # derived data stored in the model (L1: minimality)
    DERIVED = {"points", "wins", "draws", "losses", "goaldifference", "total"}
    for c, spec in classes.items():
        for a in spec.get("attributes", {}):
            if a.lower() in DERIVED:
                f("warning", f"{c}.{a}", "looks like derived data – compute it, do not store it")
```

Add a test in `../tests/test_mde_tools.py` (look at the existing ones) and run
`python -m pytest ../tests -q`. Restart OpenCode: does the agent react to the new warning?

## Extension C – Concrete syntax (15 min)

The JSON is the abstract syntax. Ask the agent for two concrete syntaxes of your example model: a
Mermaid class diagram of the metamodel, and one text line per match (`H96 2–1 HSV (R1)`). Which
information is lost in each view?

## Hand-in (part A of the portfolio)

- `notes/my-metamodel.jpg`, `models/football.mm.json`, `models/round1.model.json` (passing `cli.py all`)
- `notes/T2-notes.md`: tool-call counts, the comparison table, three design decisions, three design
  problems no tool caught
- the exported session(s)

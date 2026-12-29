# T3 – Constraints and verification in the loop

**Hannover:** Wednesday, lab block (90 min) · **DAT355:** after lecture 3, on your own · pairs · at your own pace

**Core** steps (about 85 min) are what everyone does. **Extensions** are for pairs who want more.
Each step ends with **Done when** – check it, then go on without waiting for others.

## Why

Most rules of the case – unique shirt numbers, one goalkeeper, no club plays itself – cannot be said
with classes and multiplicities. They are **constraints**, and this is where an LLM's translation
from text most often goes wrong, quietly: the constraint looks right and says something else.

Two tools catch that:

- **OCL with tests** (L2): a constraint is code. It is only trusted when a tool has shown that it
  *accepts* a valid model (positive test) and *rejects* an invalid one (negative test).
- **Alloy** (L3): a bounded analyser searches *all* small instances. It finds what your tests did not
  think of – and what OCL cannot express at all.

In this tutorial the agent writes the constraints and the Alloy; you specify first and judge after.

Before you start: T2 is done. For Alloy you need Java 17+ and the Alloy jar (T0, section 4):
`java -version` and `echo $ALLOY_JAR` must both answer. **Set `ALLOY_JAR` before you start OpenCode** –
the MCP server only sees variables that exist when OpenCode starts.

So that everybody gets comparable results, in this tutorial you work on the **reference metamodel** and a model
of round 1 **with planted faults**. Your own metamodel comes back in the capstone.

```
cp ../examples/football.mm.json  models/ref.mm.json
cp ../examples/round1.model.json models/round1-faults.model.json
python ../mde_tools/cli.py check models/ref.mm.json models/round1-faults.model.json
```

The model conforms (`0 error(s)`) – the faults are in the rules, not the types.

## Core 1 – The OCL tool and its limits (15 min)

The tool `check_ocl` evaluates OCL invariants with BESSER's B-OCL. Try it from Python first:

```
python - <<'EOF'
import sys; sys.path.insert(0, "../mde_tools")
from ocl_check import check_ocl
for r in check_ocl("models/ref.mm.json", "models/round1-faults.model.json", [
    "context Match inv noSelfMatch: self.home.name <> self.away.name",
    "context Lineup inv elevenStarters: self.starters->size() = 11",
    "context Card inv cardMinute: self.minute >= 0 and self.minute <= 120",
    "context Lineup inv oneKeeper: self.starters->select(p | p.position = Position::GK)->size() = 1",
]): print(r)
EOF
```

You should see:

```
{'invariant': 'noSelfMatch', 'result': 'VIOLATED'}       <- planted fault: a club plays itself
{'invariant': 'elevenStarters', 'result': 'holds'}
{'invariant': 'cardMinute', 'result': 'VIOLATED'}        <- planted fault: a card in minute 130
{'invariant': 'oneKeeper', 'result': 'error', ...}       <- not evaluated!
```

**`error` is not `holds`.** The tool could not evaluate the invariant, so nothing is known. Every
real tool has limits; B-OCL 1.0 in this kit has these (tested):

| Works | Does not work (gives `error`) | Do instead |
| --- | --- | --- |
| `size()`, comparisons, `and`, `or`, `not`, `implies` on numbers | Enum literals (`Position::GK`, `'GK'`) | Check the rule in Alloy (Core 4) |
| `forAll`, `exists`, `select` with a simple body | Nested iterators (`forAll` inside `forAll`), `isUnique` | Split the rule, or check it in Alloy |
| Navigation and `.name` (`self.home.name`) | `=`/`<>` between objects (`self.home <> self.away`) | Compare `.name` or ids |
| Concrete classes as context (`Card`, `Goal`) | Abstract classes as context (`MatchEvent`) | One invariant per concrete subclass |

**Done when** you have seen `holds`, `VIOLATED` and `error`, and can say what each one tells you.

## Core 2 – Specify first, without AI (10 min)

In `notes/T3-notes.md`, write for requirements **4, 6, 9 and 10** what must **never** happen – one
sentence per rule, in your own words. Example: *"Req. 6: a match whose home club is its away club."*
Aim for 8–10 sentences. These are your test cases, and later your Alloy commands.

**Done when** you have at least one "never" sentence per requirement.

## Core 3 – The agent writes invariants, and tests them (25 min)

Prompt (in OpenCode, in `football/`):

> Write OCL invariants for requirements 4, 6, 9 and 10 against models/ref.mm.json in
> models/constraints.ocl. Respect the limits in the check_ocl tool description. For each invariant,
> create one small model where it must hold and one where it must be violated
> (models/tests/<name>-pos.model.json and <name>-neg.model.json), check that both conform, and run
> check_ocl on both. Report a table: requirement, invariant, positive result, negative result.
> Rules you cannot express within the limits: list them separately and say why.

Then **check the agent**, using the exported session – not its summary:

| Check | How |
| --- | --- |
| Did it really run both tests per invariant? | Two `check_ocl` calls per invariant in the session |
| Is the negative test really negative? | Its result must be `VIOLATED` – not `error`, not `holds` |
| Does the positive test hold? | `holds` – an invariant that rejects a valid model *over-constrains* |
| Did it report `error` as success? | Search the session for `error` |
| Did it cover your "never" sentences? | Compare with Core 2 |

Write the result in `notes/T3-notes.md` as a table: requirement · invariant · positive · negative ·
verdict (correct / over-constrained / under-constrained / not evaluable). Fix at least one wrong
invariant yourself and re-run its two tests.

**Done when** every invariant in `constraints.ocl` has a positive test that `holds` and a negative test
that is `VIOLATED`, or is listed as "not evaluable in B-OCL" with the reason.

### If it goes wrong

- **The agent writes `self.home <> self.away`** – the tool says `error`. Point it to the tool
  description: compare `.name`. This is a harness lesson: the limits are in the docstring, and a good
  model reads them.
- **"Exactly one goalkeeper" with `exists`** – classic: two keepers pass. Here it cannot be evaluated
  at all (enum literal), so it belongs to Core 4.
- **Test models fail conformance** – they must be complete models (lineups need a team, a match needs a
  venue). Tell the agent to start from `round1-faults.model.json` and change one thing.

## Core 4 – Hunting faults in an LLM-written Alloy specification (25 min)

`../../04_Case-league/starter/league_rules_llm.als` was written by an LLM from requirements 6, 7, 9 and
10. It looks plausible. It has several faults. Copy it:

```
cp ../../04_Case-league/starter/league_rules_llm.als verification/
```

**Specify:** for each of your "never" sentences from Core 2 that the file covers, write an Alloy `run`
command for the forbidden situation at the end of the file. If the analyser finds an instance, the
specification allows something the requirement forbids – a fault.

```alloy
run SelfMatch       { some m: Match | m.home = m.away }              for 2 Club, 2 Round, 4 Match, 8 Player, 4 Lineup, 4 Event, 8 Int
run TwoKeepers      { some l: Lineup | #(l.starters & pos.GK) > 1 }  for 2 Club, 2 Round, 4 Match, 8 Player, 4 Lineup, 4 Event, 8 Int
run OnBenchAndPitch { some l: Lineup | some l.starters & l.bench }   for 2 Club, 2 Round, 4 Match, 8 Player, 4 Lineup, 4 Event, 8 Int
```

**Choose the scope with care.** "No instance" only means "none within the scope". With 3 starters
per lineup, two clubs already need at least 6 players; with `for 4` (at most 4 players) a correct
specification has no instances at all, and every `run` says "no instance" – which proves nothing.
Use a scope at least as large as the one in `run Example`.

Some faults show the other way round: a situation the requirements **allow** that the specification
forbids (over-constraining). For those, write a `run` for the allowed situation and expect an
instance – e.g. *a substitute scores*:

```alloy
run SubScores { some g: Goal | no l: Lineup | l.match = g.ofMatch and g.player in l.starters } for 2 Club, 2 Round, 4 Match, 8 Player, 4 Lineup, 4 Event, 8 Int
```

**Check:** run them, either with the agent

> Run each run command at the end of verification/league_rules_llm.als with run_alloy, one at a time.
> For each one that finds an instance, explain which requirement is broken and which line of the
> specification allows it. Do not fix anything yet.

or yourself (`python ../mde_tools/alloy_run.py verification/league_rules_llm.als SelfMatch`, or paste the
file into the Alloy app or alloy4fun.inesctec.pt and press *Execute*). The tool prints one line per
command: **SAT** = an instance was found (shown below the line), **UNSAT** = no instance in the scope.

**Justify and fix:** in `notes/T3-notes.md`, a table: fault · line · requirement · how you exposed it ·
fix. Fix the faults in a copy, `verification/rules.als`, and show that your "forbidden" `run` commands
now find **no** instance, your "allowed" ones (like `SubScores`) find one – and that `run Example` still finds one (otherwise the facts are inconsistent, and an
inconsistent specification "passes" every check).

**Done when** you have found at least four faults, each with the command that exposes it, and
`rules.als` passes your commands while `Example` still has an instance.

### If it goes wrong

- **`ALLOY_JAR is not set`** – set it, then *restart OpenCode*. Or use the Alloy app / alloy4fun.
- **Timeouts** – make the scope a little smaller, but keep it large enough for an instance to exist (`run Example` must still find one).
- **A `run` finds nothing in the original file** – either that rule is right, or the facts are so
  strict that nothing is possible. Check with `run Example`.

## Core 5 – What did each tool find? (10 min)

Three short answers in `notes/T3-notes.md`:

1. Which Alloy faults would your OCL tests from Core 3 have caught? Which not, and why?
2. Which faults did the agent find with a tool result, and which did it "find" by reading the file?
3. Which tool result would you need before you believed the claim *"all constraints hold"*?

## Extension A – Let the agent write the Alloy itself (20 min)

> Translate requirements 6, 7 and 9 to Alloy in verification/agent-rules.als. First check that the
> facts are consistent (a run that finds an instance), then add one run per requirement for the
> situation it forbids. Use run_alloy for every claim.

Run *your* commands from Core 4 on its file. How many faults does it have? Did it check consistency?

## Extension B – Facts or assertions? (15 min)

"Every club plays in every round" follows from the league rules when the number of clubs is even – it
is a *consequence*, not a requirement. Write it as an `assert` with a `check`, and find the scope where
it fails (an odd number of clubs). What happens if you write it as a `fact` instead?

## Extension C – OCL and Alloy for the same rule (15 min)

Take `noSelfMatch`: you have it in OCL (Core 3) and in Alloy (Core 4). Write in two sentences what each
tool can tell you that the other cannot.

## Hand-in (part A of the portfolio)

- `models/constraints.ocl` and `models/tests/` (positive and negative test models)
- `verification/league_rules_llm.als` with your run commands, and the fixed `verification/rules.als`
- `notes/T3-notes.md`: "never" sentences, invariant table, fault table, the three answers
- the exported sessions

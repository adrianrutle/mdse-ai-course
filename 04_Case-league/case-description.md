# Running case: a football competition system

This text is the single source for all labs. Students model from it, and they give the same
text to an LLM and compare. It is written like a real requirements text: mostly clear, with a
few gaps and one ambiguity on purpose.

## Requirements

1. A **competition** has a name and a season, for example "Bundesliga 2026/27". A competition is
   either a **league** or a **cup**. A league has a fixed number of rounds. Cup matches may go to
   extra time.
2. At least two **clubs** take part in a competition, and a club can take part in several
   competitions in the same season (league and cup).
3. Each club has a name, a city and one home **stadium**. A stadium has a name and a capacity, and
   two clubs may share a stadium.
4. A **player** has a name, a year of birth and a position: goalkeeper, defender, midfielder or
   forward. A player is **registered** with one club at a time and has a shirt number from 1 to 99
   there. Shirt numbers are unique within a club.
5. Players move between clubs through **transfers**. A transfer has a fee and takes place in the
   summer or winter window. A player cannot transfer to the club he already plays for.
6. A **match** belongs to one competition and one round, has a home club and an away club, a
   venue, and one **referee**. A club never plays itself and plays at most one match per round.
7. In a league, every club meets every other club twice, once at home and once away.
8. A match is scheduled, live, finished or postponed. A postponed match can be rescheduled to a
   later round. Only finished matches count in the table.
9. For each match, each club names a **lineup**: exactly eleven starters, including exactly one
   goalkeeper, and up to nine substitutes on the bench. A player cannot be both a starter and on
   the bench, and only players registered with that club can be named.
10. During a match, **events** are recorded with the minute (0–120): goals (possibly own goals),
    yellow and red cards, and substitutions (one player off, one on). Only players in the lineup
    can be involved. A player who has been sent off takes no further part in the match. A second
    yellow card means a red card.
11. The score of a finished match equals the goals recorded for each side, with own goals counting
    for the opponent.
12. The **league table** ranks clubs by points (3 for a win, 1 for a draw), then goal difference,
    then goals scored.

## What students produce from this text over the week

| Day | Artefact | Who writes it | What students do (tutorial) |
| --- | --- | --- | --- |
| 1 | Requirements check | The agent, with the student's skill | Set up the harness; sketch their own metamodel without AI (T1) |
| 2 | Metamodel and example model | The agent, checked by the MCP tools | Compare with their sketch; quality criteria; design decisions (T2) |
| 3 | OCL constraints, Alloy specification | The agent; an LLM-written spec with planted faults | Positive and negative tests; find faults with counterexamples (T3) |
| 4 | Table generator | The agent, model-first, behind a gate | Properties as tests; fix the harness when the agent slips (T4) |
| 5 | Repaired model; experiment | The agent | Judge repairs; measure the harness; start the capstone (T5) |

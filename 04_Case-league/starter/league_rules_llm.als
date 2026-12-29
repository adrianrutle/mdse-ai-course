-- "LLM-generated" Alloy specification of the football rules (Lab 3 handout).
-- Prompt used: "Write an Alloy 6 specification of requirements 6, 7, 9 and 10 of this text."
-- The output looks plausible. It is not correct. Your job: find out where, and prove it
-- with a counterexample or an instance from the Analyzer.

abstract sig Position {}
one sig GK, DF, MF, FW extends Position {}

sig Club {}
sig Round {}

sig Player {
  pos  : one Position,
  club : one Club
}

sig Match {
  home, away : one Club,
  round      : one Round
}

sig Lineup {
  match    : one Match,
  team     : one Club,
  starters : set Player,
  bench    : set Player
}

abstract sig Event {
  ofMatch : one Match,
  player  : one Player,
  minute  : one Int
}
sig Goal, YellowCard, RedCard extends Event {}

-- Requirement 6: a club never plays itself and plays at most one match per round
fact Fixtures {
  all c: Club, r: Round | some m: Match | m.round = r and c in m.home + m.away
}

-- Requirement 7: every club meets every other club twice
fact RoundRobin {
  all disj a, b: Club | some m: Match | m.home = a and m.away = b
}

-- Requirement 9: lineups
fact Lineups {
  all l: Lineup | l.team in l.match.(home + away)
  all l: Lineup | (l.starters + l.bench).club = l.team
  all l: Lineup | #l.starters = 3                       -- 11 in reality, 3 keeps it fast
  all l: Lineup | some p: l.starters | p.pos = GK
}

-- Requirement 10: events
fact Events {
  all e: Event | e.minute >= 0 and e.minute <= 120
  all e: Event | some l: Lineup | l.match = e.ofMatch and e.player in l.starters
  all r: RedCard, e: Event | (e.player = r.player and e.ofMatch = r.ofMatch) implies e.minute <= r.minute
}

run Example {} for exactly 2 Club, exactly 2 Round, exactly 2 Match, 8 Player, 4 Lineup, 4 Event, 8 Int

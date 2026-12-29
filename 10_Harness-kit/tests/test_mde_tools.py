"""Tests for the MDE tools. Run: python -m pytest tests -q   (from 10_Harness-kit/)"""
import copy
import json
import sys
from pathlib import Path

KIT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(KIT / "mde_tools"))

import mde_core  # noqa: E402

MM = json.loads((KIT / "examples/football.mm.json").read_text())
MODEL = json.loads((KIT / "examples/round1.model.json").read_text())


def errors(findings):
    return [f for f in findings if f["level"] == "error"]


def obj(model, oid):
    return next(o for o in model["objects"] if o["id"] == oid)


def test_reference_metamodel_is_clean():
    assert errors(mde_core.lint_metamodel(MM)) == []


def test_lint_finds_typical_llm_mistakes():
    bad = copy.deepcopy(MM)
    bad["classes"]["Match"]["references"]["home"]["type"] = "Team"          # unknown type
    bad["classes"]["Lineup"]["references"]["starters"]["upper"] = 0          # bad multiplicity
    bad["classes"]["Goal"]["super"] = ["Goal"]                               # cyclic inheritance
    bad["classes"]["Player"]["attributes"]["position"] = "PlayerPosition"    # unknown enum
    msgs = " | ".join(f["message"] for f in errors(mde_core.lint_metamodel(bad)))
    assert "Team" in msgs and "multiplicity" in msgs and "cyclic" in msgs and "PlayerPosition" in msgs


def test_round1_conforms():
    assert errors(mde_core.check_conformance(MM, MODEL)) == []


def test_conformance_catches_violations():
    bad = copy.deepcopy(MODEL)
    obj(bad, "m1")["home"] = "nobody"                    # dangling reference
    obj(bad, "h96_p1")["position"] = "Goalkeeper"        # not an enum literal
    obj(bad, "lu_h96")["starters"] += ["hsv_p1"] * 2     # 13 starters > 11
    obj(bad, "e1")["class"] = "MatchEvent"               # abstract class
    obj(bad, "h96_r1")["shirtNumber"] = "1"              # wrong type
    msgs = " | ".join(f["message"] for f in errors(mde_core.check_conformance(MM, bad)))
    for expected in ("dangling", "Goalkeeper", "multiplicity", "abstract", "not a Integer"):
        assert expected in msgs, expected


def test_double_containment_is_found():
    bad = copy.deepcopy(MODEL)
    obj(bad, "m2")["events"] = ["e1"]                    # e1 already contained by m1
    msgs = " | ".join(f["message"] for f in errors(mde_core.check_conformance(MM, bad)))
    assert "more than one" in msgs


def test_ocl_on_round1():
    from ocl_check import check_ocl
    invs = [
        "context Match inv noSelfMatch: self.home.name <> self.away.name",
        "context Match inv nonNegativeGoals: self.homeGoals >= 0 and self.awayGoals >= 0",
        "context Card inv cardMinute: self.minute >= 0 and self.minute <= 120",
        "context Transfer inv differentClubs: self.fromClub.name <> self.toClub.name",
        "context Lineup inv elevenStarters: self.starters->size() = 11",
        "context Registration inv validShirt: self.shirtNumber >= 1 and self.shirtNumber <= 99",
    ]
    res = {r["invariant"]: r["result"] for r in check_ocl(MM, MODEL, invs)}
    assert res == {"noSelfMatch": "VIOLATED", "nonNegativeGoals": "holds", "cardMinute": "VIOLATED",
                   "differentClubs": "VIOLATED", "elevenStarters": "holds", "validShirt": "holds"}


def test_ocl_reports_syntax_errors_instead_of_crashing():
    from ocl_check import check_ocl
    res = check_ocl(MM, MODEL, ["context Lineup inv k: self.starters->select(p | p.position = Position::GK)->size() = 1",
                                "this is not ocl"])
    assert [r["result"] for r in res] == ["error", "error"]

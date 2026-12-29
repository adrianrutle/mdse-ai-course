"""Core MDE checks used by the MCP server, the CLI and the git hook.

Metamodels and models are plain JSON so that any agent (and any student) can read and write them.

Metamodel format
----------------
{
  "name": "FootballCompetition",
  "enums":   {"Position": ["GK", "DF", "MF", "FW"]},
  "classes": {
    "Club":  {"attributes": {"name": "String", "city": "String"},
              "references": {"ground": {"type": "Stadium", "lower": 1, "upper": 1}}},
    "Match": {"abstract": false, "super": [],
              "attributes": {"round": "Integer"},
              "references": {"events": {"type": "MatchEvent", "lower": 0, "upper": -1,
                                        "containment": true}}}
  }
}
Primitive types: String, Integer, Real, Boolean. upper = -1 means unbounded.

Model format
------------
{"metamodel": "FootballCompetition",
 "objects": [{"id": "h96", "class": "Club", "name": "Hannover 96", "ground": "st_h96"},
             {"id": "m1", "class": "Match", "events": ["e1", "e2"]}]}
A single-valued reference holds an id, a many-valued reference a list of ids.
"""
from __future__ import annotations

import json
import re
from pathlib import Path

PRIMITIVES = {"String": str, "Integer": int, "Real": (int, float), "Boolean": bool}
NAME = re.compile(r"^[A-Za-z_][A-Za-z0-9_]*$")


def load(path_or_obj):
    if isinstance(path_or_obj, (dict, list)):
        return path_or_obj
    return json.loads(Path(path_or_obj).read_text(encoding="utf-8"))


# ----------------------------------------------------------------------------- metamodel
def all_supers(mm: dict, cls: str, seen=None) -> list[str]:
    seen = seen or []
    for s in mm["classes"].get(cls, {}).get("super", []):
        if s not in seen and s in mm["classes"]:
            seen.append(s)
            all_supers(mm, s, seen)
    return seen


def features(mm: dict, cls: str) -> tuple[dict, dict]:
    """Attributes and references of a class including inherited ones."""
    attrs, refs = {}, {}
    for c in reversed([cls] + all_supers(mm, cls)):
        attrs.update(mm["classes"][c].get("attributes", {}))
        refs.update(mm["classes"][c].get("references", {}))
    return attrs, refs


def is_kind_of(mm: dict, cls: str, target: str) -> bool:
    return cls == target or target in all_supers(mm, cls)


def lint_metamodel(mm_src) -> list[dict]:
    """Well-formedness and quality checks. Returns a list of findings (errors and warnings)."""
    mm = load(mm_src)
    out = []

    def f(level, where, msg):
        out.append({"level": level, "where": where, "message": msg})

    classes, enums = mm.get("classes", {}), mm.get("enums", {})
    if not classes:
        f("error", "metamodel", "no classes defined")
    types = set(classes) | set(enums) | set(PRIMITIVES)
    for name in list(classes) + list(enums):
        if not NAME.match(name):
            f("error", name, "invalid name")
        if name in classes and name in enums:
            f("error", name, "name used for both a class and an enumeration")
    for e, lits in enums.items():
        if not lits:
            f("error", e, "enumeration without literals")
        if len(set(lits)) != len(lits):
            f("error", e, "duplicate enumeration literals")
    for c, spec in classes.items():
        if c[0].islower():
            f("warning", c, "class names should start with an upper-case letter")
        for s in spec.get("super", []):
            if s not in classes:
                f("error", c, f"unknown superclass '{s}'")
        if c in all_supers(mm, c):
            f("error", c, "cyclic inheritance")
        seen = {}
        for a, t in spec.get("attributes", {}).items():
            if t not in PRIMITIVES and t not in enums:
                f("error", f"{c}.{a}", f"attribute type '{t}' is not a primitive or enumeration")
            seen[a] = "attribute"
        for r, rs in spec.get("references", {}).items():
            where = f"{c}.{r}"
            if r in seen:
                f("error", where, "feature name used twice")
            t = rs.get("type")
            if t not in classes:
                f("error", where, f"reference type '{t}' is not a class")
            lo, up = rs.get("lower", 0), rs.get("upper", 1)
            if lo < 0 or (up != -1 and up < lo) or up == 0:
                f("error", where, f"invalid multiplicity [{lo}..{up}]")
            opp = rs.get("opposite")
            if opp:
                back = classes.get(t, {}).get("references", {}).get(opp)
                if not back or back.get("type") != c or back.get("opposite") != r:
                    f("error", where, f"opposite '{opp}' is not declared symmetrically on '{t}'")
        if spec.get("abstract") and not any(c in o.get("super", []) for o in classes.values()):
            f("warning", c, "abstract class without subclasses")
    # containment: every class should be containable somewhere or be a root
    contained = {rs["type"] for spec in classes.values()
                 for rs in spec.get("references", {}).values() if rs.get("containment")}
    contained |= {c for c in classes if any(s in contained for s in all_supers(mm, c))}
    roots = [c for c in classes if c not in contained and not classes[c].get("abstract")]
    if len(roots) > 3:
        f("warning", "metamodel", f"{len(roots)} classes are not contained anywhere: {', '.join(sorted(roots))}"
          " – consider a containment hierarchy")
    # containment cycles of length 1 with lower bound >= 1 make finite models impossible
    for c, spec in classes.items():
        for r, rs in spec.get("references", {}).items():
            if rs.get("containment") and rs.get("type") == c and rs.get("lower", 0) >= 1:
                f("error", f"{c}.{r}", "mandatory self-containment: no finite model exists")
    return out


# ----------------------------------------------------------------------------- conformance
def check_conformance(mm_src, model_src) -> list[dict]:
    """Does the model conform to the metamodel? Types, attribute values, multiplicities, containment."""
    mm, model = load(mm_src), load(model_src)
    out = []

    def f(where, msg):
        out.append({"level": "error", "where": where, "message": msg})

    objs = {}
    for o in model.get("objects", []):
        if "id" not in o or "class" not in o:
            f(str(o)[:40], "object needs 'id' and 'class'")
            continue
        if o["id"] in objs:
            f(o["id"], "duplicate id")
        objs[o["id"]] = o
    container_of: dict[str, list[str]] = {}
    for oid, o in objs.items():
        cls = o["class"]
        if cls not in mm["classes"]:
            f(oid, f"unknown class '{cls}'")
            continue
        if mm["classes"][cls].get("abstract"):
            f(oid, f"class '{cls}' is abstract and cannot be instantiated")
        attrs, refs = features(mm, cls)
        for key, val in o.items():
            if key in ("id", "class"):
                continue
            if key in attrs:
                t = attrs[key]
                if t in PRIMITIVES:
                    ok = isinstance(val, PRIMITIVES[t]) and not (t in ("Integer", "Real") and isinstance(val, bool))
                    if not ok:
                        f(f"{oid}.{key}", f"value {val!r} is not a {t}")
                elif val not in mm["enums"][t]:
                    f(f"{oid}.{key}", f"'{val}' is not a literal of {t}")
            elif key in refs:
                rs = refs[key]
                targets = val if isinstance(val, list) else [val]
                if rs.get("upper", 1) == 1 and isinstance(val, list):
                    f(f"{oid}.{key}", "single-valued reference holds a list")
                for tid in targets:
                    if tid not in objs:
                        f(f"{oid}.{key}", f"dangling reference to '{tid}'")
                    elif not is_kind_of(mm, objs[tid]["class"], rs["type"]):
                        f(f"{oid}.{key}", f"'{tid}' is a {objs[tid]['class']}, expected {rs['type']}")
                    elif rs.get("containment"):
                        container_of.setdefault(tid, []).append(oid)
            else:
                f(f"{oid}.{key}", f"'{key}' is not a feature of {cls}")
        for a in attrs:
            if a not in o:
                f(f"{oid}.{a}", "attribute has no value")
        for r, rs in refs.items():
            val = o.get(r, [] if rs.get("upper", 1) != 1 else None)
            n = len(val) if isinstance(val, list) else (0 if val is None else 1)
            lo, up = rs.get("lower", 0), rs.get("upper", 1)
            if n < lo or (up != -1 and n > up):
                f(f"{oid}.{r}", f"{n} target(s), multiplicity is [{lo}..{'*' if up == -1 else up}]")
    for tid, parents in container_of.items():
        if len(parents) > 1:
            f(tid, f"contained by more than one object: {', '.join(parents)}")
    return out


def summary(findings: list[dict]) -> str:
    errors = [x for x in findings if x["level"] == "error"]
    warnings = [x for x in findings if x["level"] == "warning"]
    lines = [f"{len(errors)} error(s), {len(warnings)} warning(s)"]
    lines += [f"  [{x['level']}] {x['where']}: {x['message']}" for x in findings]
    return "\n".join(lines)

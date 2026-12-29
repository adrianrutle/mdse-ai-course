"""Count what happened in OpenCode runs, from `opencode run ... --format json` output (NDJSON).

Usage:  python count_events.py runs/A-1.ndjson runs/B-1.ndjson runs/C-1.ndjson
Prints one row per file: tool calls in total, MDE tool calls, skills loaded, errors, steps.

Written for the event format documented for `opencode run --format json` (one JSON object per
line with a "type" such as text, tool_use, step_start, step_finish, error). Field names inside an
event vary between versions, so the tool name is looked for in several places. Check one file by
hand before trusting the numbers (Dec 2026: not yet run against real OpenCode output).
"""
import json
import sys
from collections import Counter


def tool_name(ev):
    for path in (("tool",), ("name",), ("part", "tool"), ("part", "name"), ("tool_use", "name"), ("data", "tool")):
        cur = ev
        for key in path:
            cur = cur.get(key) if isinstance(cur, dict) else None
        if isinstance(cur, str):
            return cur
        if isinstance(cur, dict) and isinstance(cur.get("name"), str):
            return cur["name"]
    return "?"


def count(path):
    c, tools = Counter(), Counter()
    with open(path, encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line.startswith("{"):
                continue
            try:
                ev = json.loads(line)
            except json.JSONDecodeError:
                continue
            kind = ev.get("type", "?")
            c[kind] += 1
            if kind == "tool_use":
                tools[tool_name(ev)] += 1
    mde = sum(n for t, n in tools.items() if "mde" in t or t.endswith(("lint_metamodel", "check_conformance",
                                                                        "check_ocl", "run_alloy")))
    skills = sum(n for t, n in tools.items() if t == "skill")
    return {"tool calls": sum(tools.values()), "mde tools": mde, "skills": skills,
            "errors": c["error"], "steps": c["step_start"] or c["step_finish"], "by tool": dict(tools)}


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print(__doc__)
        sys.exit(2)
    print(f"{'run':28s} {'tools':>6s} {'mde':>5s} {'skills':>7s} {'errors':>7s} {'steps':>6s}")
    for p in sys.argv[1:]:
        r = count(p)
        print(f"{p[-28:]:28s} {r['tool calls']:6d} {r['mde tools']:5d} {r['skills']:7d} {r['errors']:7d} {r['steps']:6d}")
        print(f"{'':28s} {r['by tool']}")

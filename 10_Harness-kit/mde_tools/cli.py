"""Command-line front end for the same checks, for humans, CI and git hooks.

  python cli.py lint  models/football.mm.json
  python cli.py check models/football.mm.json models/round1.model.json
  python cli.py all   models/            # lint every *.mm.json, check every *.model.json against it

Exit code 1 if any error is found, so it can block a commit.
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import mde_core  # noqa: E402


def main(argv: list[str]) -> int:
    if len(argv) < 2:
        print(__doc__)
        return 2
    cmd, args = argv[0], argv[1:]
    findings: list[dict] = []
    if cmd == "lint":
        findings = mde_core.lint_metamodel(args[0])
    elif cmd == "check":
        findings = mde_core.lint_metamodel(args[0]) + mde_core.check_conformance(args[0], args[1])
    elif cmd == "all":
        folder = Path(args[0])
        mms = sorted(folder.glob("*.mm.json"))
        for mm in mms:
            fs = mde_core.lint_metamodel(mm)
            print(f"{mm.name}: {mde_core.summary(fs)}")
            findings += fs
            for model in sorted(folder.glob("*.model.json")):
                if mde_core.load(model).get("metamodel") == mde_core.load(mm).get("name"):
                    fs = mde_core.check_conformance(mm, model)
                    print(f"{model.name}: {mde_core.summary(fs)}")
                    findings += fs
        return 1 if any(f["level"] == "error" for f in findings) else 0
    else:
        print(__doc__)
        return 2
    print(mde_core.summary(findings))
    return 1 if any(f["level"] == "error" for f in findings) else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))

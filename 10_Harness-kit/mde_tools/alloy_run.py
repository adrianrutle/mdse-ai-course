"""Run the Alloy Analyzer (6.2, command line) on a .als file and return its text output.

Needs Java 17+ and the Alloy jar. Set ALLOY_JAR to its path, e.g.
    export ALLOY_JAR=~/tools/org.alloytools.alloy.dist.jar
Download: https://alloytools.org (Alloy 6.2.0, JAR file).

NOT YET TESTED against the real jar (the build environment did not allow running it).
Before class: run `python alloy_run.py examples/league_rules.als` and adjust ARGS if needed.
The Alloy 6.2 CLI is `java -jar <jar> exec [-c <command>] [-t <type>] <path>`; it also writes a
receipt.json with the solutions next to the output.
"""
from __future__ import annotations

import os
import subprocess
import sys
from pathlib import Path

ARGS = ["exec", "-t", "table"]


def run_alloy(path: str, command: str | None = None, timeout: int = 120) -> str:
    jar = os.environ.get("ALLOY_JAR")
    if not jar or not Path(jar).expanduser().exists():
        return "ALLOY_JAR is not set or does not point to the Alloy jar. See alloy_run.py."
    cmd = ["java", "-jar", str(Path(jar).expanduser()), *ARGS]
    if command is not None:
        cmd += ["-c", str(command)]
    cmd.append(str(Path(path).resolve()))
    try:
        p = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout)
    except subprocess.TimeoutExpired:
        return f"Alloy timed out after {timeout}s – reduce the scope."
    out = (p.stdout + "\n" + p.stderr).strip()
    return out[-6000:] if out else f"Alloy exited with code {p.returncode} and no output."


if __name__ == "__main__":
    print(run_alloy(sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else None))

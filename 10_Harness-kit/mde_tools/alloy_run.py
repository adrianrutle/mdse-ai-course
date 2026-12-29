"""Run the Alloy Analyzer (6.2, command line) on a .als file and return its text output.

Needs Java 17+ and the Alloy jar. Set ALLOY_JAR to its path, e.g.
    export ALLOY_JAR=~/tools/alloy.jar
Download: https://alloytools.org (Alloy 6.2.0, JAR file).

Tested with Alloy 6.2.0 and Java 21 (29 Dec 2026). The CLI is
`java -jar <jar> exec -f -o <dir> -t text [-c <command>] <file>`. It prints one summary line per
command (SAT = an instance was found, UNSAT = none within the scope); the instance itself is written
to a file in <dir>, which this script appends to its output.
"""
from __future__ import annotations

import os
import subprocess
import sys
import tempfile
from pathlib import Path


def run_alloy(path: str, command: str | None = None, timeout: int = 120) -> str:
    jar = os.environ.get("ALLOY_JAR")
    if not jar or not Path(jar).expanduser().exists():
        return "ALLOY_JAR is not set or does not point to the Alloy jar. See alloy_run.py."
    with tempfile.TemporaryDirectory() as out_dir:
        out = Path(out_dir) / "alloy-out"
        cmd = ["java", "-jar", str(Path(jar).expanduser()), "exec", "-f", "-o", str(out), "-t", "text"]
        if command is not None:
            cmd += ["-c", str(command)]
        cmd.append(str(Path(path).resolve()))
        try:
            p = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout)
        except subprocess.TimeoutExpired:
            return f"Alloy timed out after {timeout}s – reduce the scope."
        lines = [l for l in (p.stdout + "\n" + p.stderr).splitlines()
                 if l.strip() and not l.startswith("Picked up")]
        text = "\n".join(lines)
        for f in sorted(out.glob("*solution-0*")) if out.exists() else []:
            text += f"\n\n--- instance: {f.stem} ---\n" + f.read_text()[:4000]
    if not text and command is not None:
        return f"No output: is there a run or check command called '{command}' in {path}?"
    return text[-8000:] if text else f"Alloy exited with code {p.returncode} and no output."


if __name__ == "__main__":
    print(run_alloy(sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else None))

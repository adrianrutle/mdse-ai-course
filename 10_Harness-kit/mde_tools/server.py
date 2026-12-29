"""mde-tools: an MCP server that gives any coding agent model-checking tools.

Tools
  lint_metamodel(metamodel_path)                        – well-formedness and quality findings
  check_conformance(metamodel_path, model_path)         – does the model conform?
  check_ocl(metamodel_path, model_path, invariants)     – evaluate OCL invariants (B-OCL)
  run_alloy(als_path, command)                          – run the Alloy Analyzer on a .als file

Works with OpenCode, Goose, Codex CLI, Claude Code and the course's own mini-agent (all speak MCP).
Run standalone for testing:  npx @modelcontextprotocol/inspector python server.py
Requires: pip install mcp besser bocl   (tested with mcp 2.3.0, besser 8.11.0, bocl 1.0.4)
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

try:  # mcp >= 2.0
    from mcp.server.mcpserver import MCPServer as _Server  # noqa: E402
except ImportError:  # mcp 1.x
    from mcp.server.fastmcp import FastMCP as _Server  # noqa: E402

import mde_core  # noqa: E402

mcp = _Server("mde-tools")


@mcp.tool()
def lint_metamodel(metamodel_path: str) -> str:
    """Check a JSON metamodel for errors (unknown types, bad multiplicities, inheritance cycles, asymmetric
    opposites) and quality warnings (uncontained classes, abstract classes without subclasses).
    Run this after every change to a metamodel and fix all errors before writing models or code."""
    return mde_core.summary(mde_core.lint_metamodel(metamodel_path))


@mcp.tool()
def check_conformance(metamodel_path: str, model_path: str) -> str:
    """Check that a JSON model conforms to a JSON metamodel: classes exist and are concrete, attribute values
    have the right types, references point to existing objects of the right type, multiplicities hold,
    and every object has at most one container."""
    return mde_core.summary(mde_core.check_conformance(metamodel_path, model_path))


@mcp.tool()
def check_ocl(metamodel_path: str, model_path: str, invariants: list[str]) -> str:
    """Evaluate OCL invariants on a model. Each invariant is 'context <Class> inv <name>: <expression>'.
    Returns holds / VIOLATED / error per invariant. Limits: no '=' or '<>' between objects (compare .name or
    ids), no enum literals like Position::GK – check such rules with run_alloy instead.
    Always test an invariant on a model where it must hold AND on one where it must be violated."""
    from ocl_check import check_ocl as _check
    res = _check(metamodel_path, model_path, invariants)
    return "\n".join(f"{r['invariant']}: {r['result']}" + (f" ({r['detail']})" if r.get("detail") else "")
                     for r in res)


@mcp.tool()
def run_alloy(als_path: str, command: str | None = None) -> str:
    """Run the Alloy Analyzer on a .als file. Without 'command' all commands run; give a command's name
    to run only that one. Output: one line per command, SAT (an instance or counterexample was found, shown
    below) or UNSAT (none within the scope). A 'run' with UNSAT means the facts forbid the situation – or
    the scope is too small for any instance: check that 'run Example' (or similar) is SAT with the same scope.
    A 'check' with SAT means the assertion does not follow from the facts."""
    from alloy_run import run_alloy as _run
    return _run(als_path, command)


if __name__ == "__main__":
    mcp.run()

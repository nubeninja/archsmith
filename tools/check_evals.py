"""Check the eval suite's layout without calling a model: python3 tools/check_evals.py

Each evals/<case>/ needs a case.yaml (schema_version, name equal to the folder, expected_outcome),
a non-empty prompt.md, and graders/*.md whose frontmatter has a known `type`. The suite needs at
least MIN_CASES cases and one routing case that checks the skill stays out (a tool_used grader
with max: 0). Standard library only.
"""

from __future__ import annotations

import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
EVALS = ROOT / "evals"
MIN_CASES = 3
GRADER_TYPES = {"llm", "tool_used", "file_exists", "baseline", "regex"}


def _field(text: str, key: str) -> str | None:
    m = re.search(rf"^{key}:\s*(.+?)\s*$", text, re.M)
    return m.group(1).strip("\"'") if m else None


def problems() -> list[str]:
    out = []
    if not EVALS.is_dir():
        return ["evals/ is missing"]
    cases = sorted(p for p in EVALS.iterdir() if p.is_dir() and p.name != "results")
    if len(cases) < MIN_CASES:
        out.append(f"evals/ has {len(cases)} cases, needs at least {MIN_CASES}")
    routing = False
    for case in cases:
        rel = case.relative_to(ROOT)
        yaml = case / "case.yaml"
        if not yaml.is_file():
            out.append(f"{rel}: no case.yaml")
        else:
            text = yaml.read_text()
            for key in ("schema_version", "expected_outcome"):
                if not _field(text, key):
                    out.append(f"{rel}/case.yaml: no {key}")
            if _field(text, "name") != case.name:
                out.append(f"{rel}/case.yaml: name is {_field(text, 'name')!r}, the folder is {case.name!r}")
        prompt = case / "prompt.md"
        if not prompt.is_file() or not prompt.read_text().strip():
            out.append(f"{rel}: prompt.md is missing or empty")
        graders = sorted((case / "graders").glob("*.md"))
        if not graders:
            out.append(f"{rel}: no graders/*.md")
        for g in graders:
            text = g.read_text()
            m = re.match(r"^---\n(.*?)\n---\n(.*)$", text, re.S)
            if not m:
                out.append(f"{g.relative_to(ROOT)}: no frontmatter")
                continue
            kind = _field(m.group(1), "type")
            if kind not in GRADER_TYPES:
                out.append(f"{g.relative_to(ROOT)}: type {kind!r} is not one of {sorted(GRADER_TYPES)}")
            if not m.group(2).strip():
                out.append(f"{g.relative_to(ROOT)}: no grading text after the frontmatter")
            if kind == "tool_used" and _field(m.group(1), "max") == "0":
                routing = True
    if not routing:
        out.append("no routing case: add a case with a tool_used grader (tool: Skill, max: 0) for a request archsmith should leave alone")
    return out


def main() -> int:
    found = problems()
    for p in found:
        print(f"error: {p}", file=sys.stderr)
    if not found:
        print(f"ok: {len([p for p in EVALS.iterdir() if p.is_dir() and p.name != 'results'])} eval cases")
    return 1 if found else 0


if __name__ == "__main__":
    sys.exit(main())

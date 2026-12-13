"""Release helper: keep the version in step across files, and turn CHANGELOG.md into release notes.

    python3 tools/release.py version              print the plugin version
    python3 tools/release.py bump 0.3.0           set it everywhere, pin the marketplace to v0.3.0, open a CHANGELOG section
    python3 tools/release.py check v0.3.0         the tag matches every version, the marketplace ref and the CHANGELOG
    python3 tools/release.py check                the same, without a tag (what CI runs on every push)
    python3 tools/release.py notes v0.3.0         print that CHANGELOG section (release notes)

The version lives in four places: .claude-plugin/plugin.json (what Claude Code compares to decide
whether an installed plugin is out of date), package.json (what npm publishes), the SKILL.md
frontmatter (metadata.version) and the skill README's **Version:** line. Standard library only.

.claude-plugin/marketplace.json pins the plugin source to the release tag
({"source": "github", "repo": "nubeninja/archsmith", "ref": "v0.3.0"}), so users install the
tagged release and never an unreleased commit. `main` always equals the latest release (see
docs/RELEASING.md), so the marketplace file users read from `main` names that release's tag.
"""

from __future__ import annotations

import datetime as _dt
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PLUGIN_JSON = ROOT / ".claude-plugin" / "plugin.json"
MARKETPLACE_JSON = ROOT / ".claude-plugin" / "marketplace.json"
PACKAGE_JSON = ROOT / "package.json"
SKILL_MD = ROOT / "skills" / "archsmith" / "SKILL.md"
SKILL_README = ROOT / "skills" / "archsmith" / "README.md"
CHANGELOG = ROOT / "CHANGELOG.md"

SEMVER = re.compile(r"^(0|[1-9]\d*)\.(0|[1-9]\d*)\.(0|[1-9]\d*)(?:-(alpha|beta|rc)\.(0|[1-9]\d*))?$")
PLUGIN_NAME = "archsmith"
REPO = "nubeninja/archsmith"
SKILL_VERSION_RE = re.compile(r'^(\s+version:\s*)"?([^"\s]+)"?\s*$', re.M)
README_VERSION_RE = re.compile(r"(\*\*Version:\*\* )(\S+)")


def parse(version: str) -> re.Match:
    m = SEMVER.match(version)
    if not m:
        raise ValueError(f"{version!r} is not X.Y.Z or X.Y.Z-(alpha|beta|rc).N")
    return m


def is_prerelease(version: str) -> bool:
    return parse(version).group(4) is not None


def _json(path: Path) -> dict:
    return json.loads(path.read_text())


def _write_json(path: Path, data: dict) -> None:
    path.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n")


def plugin_version() -> str:
    return _json(PLUGIN_JSON)["version"]


def marketplace_source(version: str) -> dict:
    """The marketplace plugin source for a release: this repo at tag v<version>."""
    return {"source": "github", "repo": REPO, "ref": f"v{version}"}


def marketplace_entry(market: dict | None = None) -> dict | None:
    market = market if market is not None else _json(MARKETPLACE_JSON)
    return next((p for p in market.get("plugins", []) if p.get("name") == PLUGIN_NAME), None)


def _frontmatter(text: str) -> str:
    m = re.match(r"^---\n(.*?)\n---\n", text, re.S)
    return m.group(1) if m else ""


def skill_version() -> str | None:
    m = SKILL_VERSION_RE.search(_frontmatter(SKILL_MD.read_text()))
    return m.group(2) if m else None


def readme_version() -> str | None:
    m = README_VERSION_RE.search(SKILL_README.read_text())
    return m.group(2) if m else None


def version_problems() -> list[str]:
    """Every way the version fields and the marketplace ref disagree or are malformed."""
    v = plugin_version()
    try:
        parse(v)
    except ValueError as exc:
        return [f"plugin.json version: {exc}"]
    problems = []
    others = {
        "package.json version": _json(PACKAGE_JSON).get("version"),
        "SKILL.md metadata.version": skill_version(),
        "skills/archsmith/README.md **Version:**": readme_version(),
    }
    for where, found in others.items():
        if found != v:
            problems.append(f"{where} is {found!r}, plugin.json has {v!r}: run `python3 tools/release.py bump {v}`")
    entry = marketplace_entry()
    if entry is None:
        problems.append(f"marketplace.json does not list the plugin {PLUGIN_NAME!r}")
    else:
        if entry.get("source") != marketplace_source(v):
            problems.append(
                f"marketplace.json source is {json.dumps(entry.get('source'))}, expected "
                f"{json.dumps(marketplace_source(v))}: run `python3 tools/release.py bump {v}`"
            )
        if "version" in entry:
            problems.append("marketplace.json entry carries a version; plugin.json is the only source of it, remove it")
    return problems


def changelog_section(version: str) -> str | None:
    text = CHANGELOG.read_text()
    m = re.search(rf"^## \[{re.escape(version)}\][^\n]*\n(.*?)(?=^## \[|\Z)", text, re.S | re.M)
    return m.group(1).strip() if m else None


def cmd_check(tag: str | None) -> int:
    problems = []
    if tag is not None:
        if not tag.startswith("v"):
            print(f"error: tag {tag!r} must look like v1.2.3 or v1.2.3-beta.1", file=sys.stderr)
            return 1
        version = tag[1:]
        try:
            parse(version)
        except ValueError as exc:
            problems.append(f"tag: {exc}")
        if plugin_version() != version:
            problems.append(f"tag {tag} but plugin.json version is {plugin_version()!r}: run `python3 tools/release.py bump {version}`")
    problems += version_problems()
    version = plugin_version()
    if "## [Unreleased]" not in CHANGELOG.read_text():
        problems.append("CHANGELOG.md has no '## [Unreleased]' section")
    if tag is not None and not changelog_section(version):
        problems.append(f"CHANGELOG.md has no '## [{version}]' section with content")
    for p in problems:
        print(f"error: {p}", file=sys.stderr)
    if not problems:
        what = f"{tag} matches" if tag else f"{version}: in step across"
        kind = f" ({'pre-release' if is_prerelease(version) else 'release'})" if tag else ""
        print(f"ok: {what} plugin.json, package.json, SKILL.md, the skill README, the marketplace ref and CHANGELOG.md{kind}")
    return 1 if problems else 0


def cmd_notes(tag: str) -> int:
    section = changelog_section(tag.lstrip("v"))
    if not section:
        print(f"error: no CHANGELOG.md section for {tag}", file=sys.stderr)
        return 1
    print(section)
    return 0


def cmd_bump(version: str) -> int:
    parse(version)
    for path in (PLUGIN_JSON, PACKAGE_JSON):
        data = _json(path)
        data["version"] = version
        if path == PACKAGE_JSON:
            # package.json keeps its compact hand-written layout: change only the version line.
            text = path.read_text()
            path.write_text(re.sub(r'("version":\s*")[^"]+(")', rf"\g<1>{version}\g<2>", text, count=1))
        else:
            _write_json(path, data)
    skill = SKILL_MD.read_text()
    fm = _frontmatter(skill)
    if not SKILL_VERSION_RE.search(fm):
        raise ValueError("SKILL.md frontmatter has no metadata.version line")
    SKILL_MD.write_text(skill.replace(fm, SKILL_VERSION_RE.sub(rf'\g<1>"{version}"', fm, count=1), 1))
    readme = SKILL_README.read_text()
    if not README_VERSION_RE.search(readme):
        raise ValueError("skills/archsmith/README.md has no **Version:** line")
    SKILL_README.write_text(README_VERSION_RE.sub(rf"\g<1>{version}", readme, count=1))
    market = _json(MARKETPLACE_JSON)
    entry = marketplace_entry(market)
    if entry is None:
        raise ValueError(f"marketplace.json does not list the plugin {PLUGIN_NAME!r}")
    entry["source"] = marketplace_source(version)
    entry.pop("version", None)
    _write_json(MARKETPLACE_JSON, market)
    log = CHANGELOG.read_text()
    if f"## [{version}]" not in log:
        today = _dt.date.today().isoformat()
        log = log.replace("## [Unreleased]\n", f"## [Unreleased]\n\n## [{version}] - {today}\n", 1)
        CHANGELOG.write_text(log)
    print(f"version set to {version}, marketplace pinned to v{version}; the Unreleased notes now sit under [{version}].")
    print(
        f"Review CHANGELOG.md, commit on a release branch, merge it into main, then tag main at once "
        f"(installs from main fail until the tag exists): git tag -s v{version} -m v{version} && git push origin v{version}"
    )
    return 0


def main(argv: list[str]) -> int:
    try:
        if argv == ["version"]:
            print(plugin_version())
            return 0
        if argv == ["check"]:
            return cmd_check(None)
        if len(argv) == 2 and argv[0] in {"bump", "check", "notes"}:
            return {"bump": cmd_bump, "check": cmd_check, "notes": cmd_notes}[argv[0]](argv[1])
    except ValueError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1
    print(__doc__, file=sys.stderr)
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))

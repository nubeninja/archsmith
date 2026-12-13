"""Tests for tools/release.py, run on a copy of the repo's release files in a temporary folder."""
import contextlib
import io
import json
import os
import shutil
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))

import release  # noqa: E402

FILES = [
    ".claude-plugin/plugin.json",
    ".claude-plugin/marketplace.json",
    "package.json",
    "skills/archsmith/SKILL.md",
    "skills/archsmith/README.md",
    "CHANGELOG.md",
]


class ReleaseTest(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.tmp)
        for f in FILES:
            (self.tmp / f).parent.mkdir(parents=True, exist_ok=True)
            shutil.copy(ROOT / f, self.tmp / f)
        self.saved = {}
        for name in ("PLUGIN_JSON", "MARKETPLACE_JSON", "PACKAGE_JSON", "SKILL_MD", "SKILL_README", "CHANGELOG"):
            self.saved[name] = getattr(release, name)
            setattr(release, name, self.tmp / self.saved[name].relative_to(ROOT))
        self.addCleanup(lambda: [setattr(release, k, v) for k, v in self.saved.items()])

    def run_main(self, *argv):
        out, err = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            rc = release.main(list(argv))
        return rc, out.getvalue(), err.getvalue()

    def test_repo_is_in_step(self):
        rc, out, err = self.run_main("check")
        self.assertEqual(rc, 0, err)

    def test_released_version_checks_against_its_tag(self):
        v = release.plugin_version()
        rc, _, err = self.run_main("check", f"v{v}")
        self.assertEqual(rc, 0, err)

    def test_wrong_tag_fails(self):
        rc, _, err = self.run_main("check", "v9.9.9")
        self.assertEqual(rc, 1)
        self.assertIn("plugin.json version", err)

    def test_tag_without_v_fails(self):
        rc, _, _ = self.run_main("check", release.plugin_version())
        self.assertEqual(rc, 1)

    def test_bump_sets_every_field_and_pins_the_marketplace(self):
        log = release.CHANGELOG.read_text().replace("## [Unreleased]\n", "## [Unreleased]\n\n### Fixed\n\n- A thing.\n", 1)
        release.CHANGELOG.write_text(log)
        rc, _, err = self.run_main("bump", "0.9.0-beta.1")
        self.assertEqual(rc, 0, err)
        self.assertEqual(release.plugin_version(), "0.9.0-beta.1")
        self.assertEqual(json.loads(release.PACKAGE_JSON.read_text())["version"], "0.9.0-beta.1")
        self.assertEqual(release.skill_version(), "0.9.0-beta.1")
        self.assertEqual(release.readme_version(), "0.9.0-beta.1")
        entry = release.marketplace_entry()
        self.assertEqual(entry["source"], {"source": "github", "repo": "nubeninja/archsmith", "ref": "v0.9.0-beta.1"})
        self.assertNotIn("version", entry)
        self.assertIn("A thing.", release.changelog_section("0.9.0-beta.1"))
        rc, _, err = self.run_main("check", "v0.9.0-beta.1")
        self.assertEqual(rc, 0, err)
        self.assertTrue(release.is_prerelease("0.9.0-beta.1"))

    def test_bump_keeps_package_json_layout(self):
        before = release.PACKAGE_JSON.read_text()
        self.run_main("bump", "0.9.0")
        after = release.PACKAGE_JSON.read_text()
        self.assertEqual(len(before.splitlines()), len(after.splitlines()))

    def test_bad_version_is_refused(self):
        rc, _, err = self.run_main("bump", "1.0")
        self.assertEqual(rc, 1)
        self.assertIn("is not X.Y.Z", err)

    def test_unpinned_marketplace_fails(self):
        market = json.loads(release.MARKETPLACE_JSON.read_text())
        market["plugins"][0]["source"] = "./"
        release.MARKETPLACE_JSON.write_text(json.dumps(market))
        rc, _, err = self.run_main("check")
        self.assertEqual(rc, 1)
        self.assertIn("marketplace.json source", err)

    def test_notes_prints_the_section(self):
        v = release.plugin_version()
        rc, out, _ = self.run_main("notes", f"v{v}")
        self.assertEqual(rc, 0)
        self.assertTrue(out.strip())
        rc, _, _ = self.run_main("notes", "v9.9.9")
        self.assertEqual(rc, 1)


if __name__ == "__main__":
    unittest.main()

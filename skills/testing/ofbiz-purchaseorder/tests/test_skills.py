"""Structural checks for the P2P skills tree and manifest."""
from __future__ import annotations

import re
import unittest

import yaml

import support


class SkillsTreeTests(unittest.TestCase):
    def test_entry_skill_has_name_and_description(self):
        text = (support.SKILLS_DIR / "SKILL.md").read_text(encoding="utf-8")
        m = re.match(r"^---\s*\n(.*?)\n---\s*\n", text, re.S)
        self.assertIsNotNone(m, "SKILL.md must start with YAML frontmatter")
        meta = yaml.safe_load(m.group(1))
        self.assertTrue(meta.get("name"))
        self.assertTrue(meta.get("description"))

    def test_manifest_files_all_exist(self):
        manifest = yaml.safe_load(
            (support.SKILLS_DIR / "MANIFEST.yaml").read_text(encoding="utf-8")
        )
        missing = []
        for group in manifest["groups"].values():
            for name in group["files"]:
                if not (support.SKILLS_DIR / group["path"] / name).exists():
                    missing.append(f"{group['path']}{name}")
        for shared in manifest["shared"]:
            if not (support.SKILLS_DIR / shared).exists():
                missing.append(shared)
        self.assertEqual(missing, [])

    def test_every_clause_file_has_frontmatter_and_skill_id(self):
        bad = []
        for path in support.SKILLS_DIR.rglob("*.md"):
            rel = path.relative_to(support.SKILLS_DIR)
            if rel.parts[0] in ("assets",) or rel.name in ("README.md", "SKILL.md"):
                continue
            text = path.read_text(encoding="utf-8")
            m = re.match(r"^---\s*\n(.*?)\n---\s*\n", text, re.S)
            if not m:
                bad.append(f"{rel}: no frontmatter")
                continue
            meta = yaml.safe_load(m.group(1))
            if not isinstance(meta, dict) or not meta.get("skill_id"):
                bad.append(f"{rel}: no skill_id")
        self.assertEqual(bad, [])


if __name__ == "__main__":
    unittest.main()

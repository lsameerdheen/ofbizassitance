"""Structural checks for the shipment skills tree, manifest and wiring."""
from __future__ import annotations

import re

import yaml

import support


def _frontmatter(path):
    text = path.read_text(encoding="utf-8")
    match = re.match(r"^---\s*\n(.*?)\n---\s*\n", text, re.S)
    assert match is not None, f"{path} must start with YAML frontmatter"
    return yaml.safe_load(match.group(1))


def test_entry_skill_has_name_and_description():
    meta = _frontmatter(support.SKILLS_DIR / "SKILL.md")
    assert meta.get("name")
    assert meta.get("description")


def test_manifest_files_all_exist():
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
    assert missing == []


def test_every_clause_file_has_frontmatter_and_skill_id():
    bad = []
    for path in support.SKILLS_DIR.rglob("*.md"):
        rel = path.relative_to(support.SKILLS_DIR)
        if rel.parts[0] in ("assets",) or rel.name in ("README.md", "SKILL.md"):
            continue
        text = path.read_text(encoding="utf-8")
        match = re.match(r"^---\s*\n(.*?)\n---\s*\n", text, re.S)
        if not match:
            bad.append(f"{rel}: no frontmatter")
            continue
        meta = yaml.safe_load(match.group(1))
        if not isinstance(meta, dict) or not meta.get("skill_id"):
            bad.append(f"{rel}: no skill_id")
    assert bad == []


def test_skill_for_paths_exist():
    support.bootstrap_path()
    import systemonedecition as routing

    missing = [
        f"{domain}: {skill}"
        for domain, skill in routing._SKILL_FOR.items()
        if not (support.SHIP_DIR / skill).exists()
    ]
    assert missing == []


def test_closure_skill_paths_exist():
    support.bootstrap_path()
    import systemonedecition as routing

    missing = [
        f"{action}: {skill}"
        for action, skill in routing._CLOSURE_SKILL.items()
        if not (support.SHIP_DIR / skill).exists()
    ]
    assert missing == []


def test_shared_files_are_loaded_by_manifest():
    manifest = yaml.safe_load(
        (support.SKILLS_DIR / "MANIFEST.yaml").read_text(encoding="utf-8")
    )
    assert manifest["spec"] == "OFBiz-SHP-CS-1.0"
    shared = set(manifest["shared"])
    for expected in (
        "_shared/00-overview.md",
        "_shared/01-terms.md",
        "_shared/02-guard-rails.md",
        "_shared/03-formulas.md",
        "_shared/04-table-map.md",
        "_shared/05-compliance.md",
    ):
        assert expected in shared


def test_manifest_groups_cover_the_clause_tree():
    manifest = yaml.safe_load(
        (support.SKILLS_DIR / "MANIFEST.yaml").read_text(encoding="utf-8")
    )
    assert set(manifest["groups"]) == {
        "outbound",
        "packing",
        "delivery",
        "closure",
    }


def test_approval_tools_are_declared_for_interrupts():
    source = (support.SHIP_DIR / "tools" / "ofbiz_tools.py").read_text(encoding="utf-8")
    for tool_name in (
        "create_shipment",
        "mark_picked",
        "mark_packed",
        "mark_shipped",
        "confirm_delivery",
        "cancel_shipment",
        "close_shipment",
        "archive_shipment",
    ):
        assert f'@tool("{tool_name}"' in source, f"{tool_name} is not a tool"


def test_guard_rules_documented_in_shared_file():
    text = (support.SKILLS_DIR / "_shared" / "02-guard-rails.md").read_text(
        encoding="utf-8"
    )
    for rule in (
        "R-SHP-001",
        "R-SHP-002",
        "R-SHP-003",
        "R-SHP-004",
        "R-SHP-005",
    ):
        assert rule in text

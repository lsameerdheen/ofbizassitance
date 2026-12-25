"""Structural checks for the facility & inventory skills tree, manifest and wiring."""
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


CLAUSE_KEYS = (
    "skill_id",
    "clause",
    "domain",
    "operation_group",
    "operation_type",
    "primary_tables",
    "applies_rules",
    "formulas",
    "requires",
    "provides",
    "signals",
    "tags",
)


def test_every_clause_file_has_frontmatter_and_skill_id():
    bad = []
    for path in support.SKILLS_DIR.rglob("*.md"):
        rel = path.relative_to(support.SKILLS_DIR)
        if rel.parts[0] in ("assets", "_shared") or rel.name in ("README.md", "SKILL.md"):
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


def test_clause_frontmatter_has_the_required_keys():
    bad = []
    for group in ("05-facility", "06-stock", "07-stocktake", "08-closure"):
        for path in (support.SKILLS_DIR / group).glob("*.md"):
            meta = _frontmatter(path)
            missing = [k for k in CLAUSE_KEYS if k not in meta]
            if missing:
                bad.append(f"{path.name}: {missing}")
            if meta.get("domain") != "facility_inventory":
                bad.append(f"{path.name}: domain is {meta.get('domain')!r}")
    assert bad == []


def test_skill_for_paths_exist():
    support.bootstrap_path()
    import systemonedecition as routing

    missing = [
        f"{domain}: {skill}"
        for domain, skill in routing._SKILL_FOR.items()
        if not (support.FACILITY_DIR / skill).exists()
    ]
    assert missing == []


def test_closure_skill_paths_exist():
    support.bootstrap_path()
    import systemonedecition as routing

    missing = [
        f"{action}: {skill}"
        for action, skill in routing._CLOSURE_SKILL.items()
        if not (support.FACILITY_DIR / skill).exists()
    ]
    assert missing == []


def test_shared_files_are_loaded_by_manifest():
    manifest = yaml.safe_load(
        (support.SKILLS_DIR / "MANIFEST.yaml").read_text(encoding="utf-8")
    )
    assert manifest["spec"] == "OFBiz-FAC-CS-1.0"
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
        "facility",
        "stock",
        "stocktake",
        "closure",
    }


def test_approval_tools_are_declared():
    source = (support.FACILITY_DIR / "tools" / "ofbiz_tools.py").read_text(
        encoding="utf-8"
    )
    # These are the tools actually exported by the current tool module. The
    # routing constants also name closure tools that are not implemented yet;
    # this check deliberately tracks the declared surface, not the roadmap.
    for tool_name in (
        "create_facility",
        "create_facility_location",
        "create_facility_contact_mech",
        "create_facility_calendar",
        "create_inventory_item",
        "create_inventory_item_detail",
        "create_inventory_transfer",
        "create_physical_inventory",
        "create_inventory_item_variance",
    ):
        assert f'@tool("{tool_name}"' in source, f"{tool_name} is not a tool"


def test_approval_actions_match_the_generation_prompt():
    support.bootstrap_path()
    import systemonedecition as routing

    assert routing._APPROVAL_ACTIONS == {
        "create_facility",
        "create_item",
        "transfer",
        "physical",
        "variance",
        "close",
        "archive",
    }
    # The doc names the tools, not the routing verbs; both must stay in sync.
    assert routing._APPROVAL_TOOLS == {
        "create_facility",
        "create_inventory_item",
        "create_inventory_transfer",
        "create_physical_inventory",
        "create_inventory_item_variance",
        "close_facility_audit",
        "archive_facility",
    }


def test_guard_rules_documented_in_shared_file():
    text = (support.SKILLS_DIR / "_shared" / "02-guard-rails.md").read_text(
        encoding="utf-8"
    )
    for rule in (
        "R-FAC-001",
        "R-FAC-002",
        "R-FAC-003",
        "R-FAC-004",
        "R-FAC-005",
        "R-FAC-IMM",
        "R-FAC-000",
    ):
        assert rule in text


def test_service_substitutions_are_documented():
    text = (support.SKILLS_DIR / "assets" / "facility_inventory-domain.md").read_text(
        encoding="utf-8"
    )
    for marker in (
        "createFacilityCalendar",
        "setInventoryItemStatus",
        "AUDIT_CLOSED",
        "ARCHIVED",
    ):
        assert marker in text

"""Structural checks for the work-effort skills tree, manifest and wiring."""
from __future__ import annotations

import re

import yaml

import support

import systemonedecition as routing


def _frontmatter(path):
    text = path.read_text(encoding="utf-8")
    match = re.match(r"^---\s*\n(.*?)\n---\s*\n", text, re.S)
    assert match is not None, f"{path} must start with YAML frontmatter"
    return yaml.safe_load(match.group(1))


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

SHARED_FILES = (
    "00-overview.md",
    "01-terms.md",
    "02-guard-rails.md",
    "03-formulas.md",
    "04-table-map.md",
    "05-compliance.md",
)


def test_entry_skill_has_name_and_description():
    meta = _frontmatter(support.SKILLS_DIR / "SKILL.md")
    assert meta.get("name")
    assert meta.get("description")


def test_manifest_files_all_exist():
    manifest = yaml.safe_load(
        (support.SKILLS_DIR / "MANIFEST.yaml").read_text(encoding="utf-8")
    )
    assert manifest["spec"] == "OFBiz-WORKEFFORT-CS-1.0"
    missing = []
    for group in manifest["groups"].values():
        for name in group["files"]:
            if not (support.SKILLS_DIR / group["path"] / name).exists():
                missing.append(f"{group['path']}{name}")
    for shared in manifest["shared"]:
        if not (support.SKILLS_DIR / shared).exists():
            missing.append(shared)
    assert missing == []


def test_manifest_groups_match_the_three_routes_plus_closure():
    manifest = yaml.safe_load(
        (support.SKILLS_DIR / "MANIFEST.yaml").read_text(encoding="utf-8")
    )
    assert list(manifest["groups"]) == ["work", "time", "progress", "closure"]
    assert manifest["groups"]["work"]["clause"] == 5
    assert manifest["groups"]["time"]["clause"] == 6
    assert manifest["groups"]["progress"]["clause"] == 7
    assert manifest["groups"]["closure"]["clause"] == 8


def test_every_clause_file_has_the_full_frontmatter():
    bad = []
    for path in support.SKILLS_DIR.rglob("*.md"):
        rel = path.relative_to(support.SKILLS_DIR)
        if rel.parts[0] in ("assets",) or rel.name in (
            "README.md",
            "SKILL.md",
            *SHARED_FILES,
        ):
            continue
        meta = _frontmatter(path)
        missing = [k for k in CLAUSE_KEYS if k not in meta]
        if missing:
            bad.append(f"{rel}: missing {missing}")
        elif meta.get("domain") != "workeffort":
            bad.append(f"{rel}: domain is not workeffort")
    assert bad == []


def test_clause_skill_ids_are_unique_and_prefixed():
    ids = []
    for path in support.SKILLS_DIR.rglob("*.md"):
        if path.name in ("README.md", "SKILL.md") or "assets" in path.parts:
            continue
        meta = _frontmatter(path)
        ids.append(meta["skill_id"])
        assert meta["skill_id"].startswith("ofbiz-workeffort."), path
    assert len(ids) == len(set(ids))


def test_routing_skill_paths_all_exist():
    for domain, rel in routing._SKILL_FOR.items():
        assert (support.SKILLS_DIR / rel.removeprefix("skills/")).exists(), (
            domain,
            rel,
        )
    for action, rel in routing._CLOSURE_SKILL.items():
        assert (support.SKILLS_DIR / rel.removeprefix("skills/")).exists(), (
            action,
            rel,
        )


def test_approval_set_matches_the_documented_seven_actions():
    documented = {
        "create_work_effort",
        "assign_work_effort",
        "create_time_entry",
        "approve_timesheet",
        "update_work_effort_status",
        "close_work_effort",
        "archive_work_effort",
    }
    assert routing._APPROVAL_ACTIONS == documented
    skill_text = (support.SKILLS_DIR / "SKILL.md").read_text(encoding="utf-8")
    for action in documented:
        assert action in skill_text


def test_interrupt_on_set_is_read_from_agent_source():
    source = (support.WORKEFFORT_DIR / "agent.py").read_text(encoding="utf-8")
    block = re.search(r"interrupt_on=\{(.*?)\}", source, re.S)
    assert block is not None, "agent.py must declare interrupt_on"
    tools = set(re.findall(r'"([a-z_]+)"\s*:', block.group(1)))
    assert tools == {
        "approve_timesheet",
        "close_work_effort",
        "archive_work_effort",
    }


def test_closure_actions_are_owned_by_the_orchestrator():
    source = (support.WORKEFFORT_DIR / "agent.py").read_text(encoding="utf-8")
    assert '_CLOSURE_ACTIONS = ("close_work_effort", "archive_work_effort")' in source
    assert set(routing._CLOSURE_TOOL) == {"close_work_effort", "archive_work_effort"}
    assert set(routing._CLOSURE_SKILL) == {"close_work_effort", "archive_work_effort"}


def test_shared_guard_rails_document_every_rule():
    text = (support.SKILLS_DIR / "_shared" / "02-guard-rails.md").read_text(
        encoding="utf-8"
    )
    for rule in (
        "R-WE-001",
        "R-WE-002",
        "R-WE-003",
        "R-WE-004",
        "R-WE-005",
        "R-WE-IMM",
        "R-WE-000",
    ):
        assert rule in text
    assert "TODO-REVIEW" in text


def test_compliance_covers_pii_time_terminal_actions_and_segregation():
    text = (support.SKILLS_DIR / "_shared" / "05-compliance.md").read_text(
        encoding="utf-8"
    )
    lowered = text.lower()
    assert "pii" in lowered
    assert "time" in lowered
    assert "terminal" in lowered
    assert "segregation of duties" in lowered


def test_service_substitutions_are_documented():
    text = (support.SKILLS_DIR / "SKILL.md").read_text(encoding="utf-8")
    for marker in (
        "createWorkEffortStatus",
        "updateWorkEffort",
        "createWorkEffortAttribute",
        "expireWorkEffortPartyAssignment",
        "createWorkEffortAssoc",
        "estimated_start_date",
    ):
        assert marker in text, marker


def test_derived_rules_are_marked_todo_review():
    text = (support.SKILLS_DIR / "SKILL.md").read_text(encoding="utf-8")
    assert "TODO-REVIEW" in text
    for rule in ("R-WE-001", "R-WE-002", "R-WE-003", "R-WE-004", "R-WE-005"):
        assert rule in text, rule


def test_readme_references_every_clause_group():
    text = (support.SKILLS_DIR / "README.md").read_text(encoding="utf-8")
    for folder in ("05-work", "06-time", "07-progress", "08-closure"):
        assert folder in text

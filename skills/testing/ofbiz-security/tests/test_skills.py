"""Structural checks for the security skills tree, manifest and wiring."""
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
    assert manifest["spec"] == "OFBiz-SECURITY-CS-1.0"
    missing = []
    for group in manifest["groups"].values():
        for name in group["files"]:
            if not (support.SKILLS_DIR / group["path"] / name).exists():
                missing.append(f"{group['path']}{name}")
    for shared in manifest["shared"]:
        if not (support.SKILLS_DIR / shared).exists():
            missing.append(shared)
    assert missing == []


def test_manifest_groups_match_the_three_routes():
    manifest = yaml.safe_load(
        (support.SKILLS_DIR / "MANIFEST.yaml").read_text(encoding="utf-8")
    )
    assert list(manifest["groups"]) == ["identity", "access", "closure"]
    assert manifest["groups"]["identity"]["clause"] == 5
    assert manifest["groups"]["access"]["clause"] == 6
    assert manifest["groups"]["closure"]["clause"] == 7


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
        elif meta.get("domain") != "security":
            bad.append(f"{rel}: domain is not security")
    assert bad == []


def test_clause_skill_ids_are_unique_and_prefixed():
    ids = []
    for path in support.SKILLS_DIR.rglob("*.md"):
        if path.name in ("README.md", "SKILL.md") or "assets" in path.parts:
            continue
        meta = _frontmatter(path)
        ids.append(meta["skill_id"])
        assert meta["skill_id"].startswith("ofbiz-security."), path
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


def test_approval_set_matches_the_documented_six_actions():
    documented = {
        "create_user_login",
        "create_security_group",
        "create_security_group_permission",
        "assign_user_security_group",
        "deactivate_login",
        "archive_audit_log",
    }
    assert routing._APPROVAL_ACTIONS == documented
    skill_text = (support.SKILLS_DIR / "SKILL.md").read_text(encoding="utf-8")
    for action in documented:
        assert action in skill_text


def test_interrupt_on_set_is_read_from_agent_source():
    source = (support.SECURITY_DIR / "agent.py").read_text(encoding="utf-8")
    block = re.search(r"interrupt_on=\{(.*?)\}", source, re.S)
    assert block is not None, "agent.py must declare interrupt_on"
    tools = set(re.findall(r'"([a-z_]+)"\s*:', block.group(1)))
    assert tools == {
        "assign_user_security_group",
        "deactivate_login",
        "archive_audit_log",
    }


def test_closure_actions_are_owned_by_the_orchestrator():
    source = (support.SECURITY_DIR / "agent.py").read_text(encoding="utf-8")
    assert (
        '_CLOSURE_ACTIONS = ("deactivate_login", "archive_audit_log")' in source
    )
    assert set(routing._CLOSURE_TOOL) == {"deactivate_login", "archive_audit_log"}
    assert set(routing._CLOSURE_SKILL) == {"deactivate_login", "archive_audit_log"}


def test_shared_guard_rails_document_every_rule():
    text = (support.SKILLS_DIR / "_shared" / "02-guard-rails.md").read_text(
        encoding="utf-8"
    )
    for rule in (
        "R-SEC-001",
        "R-SEC-002",
        "R-SEC-003",
        "R-SEC-004",
        "R-SEC-005",
        "R-SEC-006",
        "R-SEC-IMM",
        "R-SEC-000",
    ):
        assert rule in text
    assert "TODO-REVIEW" in text


def test_compliance_covers_credentials_terminal_actions_and_segregation():
    text = (support.SKILLS_DIR / "_shared" / "05-compliance.md").read_text(
        encoding="utf-8"
    )
    lowered = text.lower()
    assert "credential" in lowered
    assert "pii" in lowered
    assert "terminal" in lowered
    assert "segregation of duties" in lowered


def test_service_substitutions_are_documented():
    text = (support.SKILLS_DIR / "SKILL.md").read_text(encoding="utf-8")
    for marker in (
        "createUserLoginHistory",
        "updateUserLoginSecurity",
        "addSecurityPermissionToSecurityGroup",
        "expireSecurityPermissionToSecurityGroup",
        "addUserLoginToSecurityGroup",
        "SECURITY_PERMISSION_DOMAIN",
    ):
        assert marker in text, marker


def test_readme_references_every_clause_group():
    text = (support.SKILLS_DIR / "README.md").read_text(encoding="utf-8")
    for folder in ("05-identity", "06-access", "07-closure"):
        assert folder in text

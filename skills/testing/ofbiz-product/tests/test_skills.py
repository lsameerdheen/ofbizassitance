"""Structural checks for the product skills tree, manifest and wiring."""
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


def test_clause_frontmatter_has_the_required_keys():
    bad = []
    for group in ("05-catalogue", "06-pricing", "07-sourcing", "08-closure"):
        for path in (support.SKILLS_DIR / group).glob("*.md"):
            meta = _frontmatter(path)
            missing = [k for k in CLAUSE_KEYS if k not in meta]
            if missing:
                bad.append(f"{path.name}: {missing}")
            if meta.get("domain") != "product":
                bad.append(f"{path.name}: domain is {meta.get('domain')!r}")
    assert bad == []


def test_clause_directories_match_the_manifest():
    manifest = yaml.safe_load(
        (support.SKILLS_DIR / "MANIFEST.yaml").read_text(encoding="utf-8")
    )
    for group in manifest["groups"].values():
        on_disk = {
            p.name for p in (support.SKILLS_DIR / group["path"]).glob("*.md")
        }
        assert on_disk == set(group["files"]), group["path"]


def test_skill_for_paths_exist():
    support.bootstrap_path()
    import systemonedecition as routing

    missing = [
        f"{domain}: {skill}"
        for domain, skill in routing._SKILL_FOR.items()
        if not (support.PRODUCT_DIR / skill).exists()
    ]
    assert missing == []


def test_closure_skill_paths_exist():
    support.bootstrap_path()
    import systemonedecition as routing

    missing = [
        f"{action}: {skill}"
        for action, skill in routing._CLOSURE_SKILL.items()
        if not (support.PRODUCT_DIR / skill).exists()
    ]
    assert missing == []


def test_skill_for_mapping_matches_the_document():
    support.bootstrap_path()
    import systemonedecition as routing

    assert routing._SKILL_FOR == {
        "catalogue": "skills/05-catalogue/05.1-product-create.md",
        "pricing": "skills/06-pricing/06.1-product-price.md",
        "sourcing": "skills/07-sourcing/07.1-supplier-product.md",
        "router": "skills/SKILL.md",
    }
    assert routing._CLOSURE_SKILL == {
        "discontinue_product": "skills/08-closure/08.1-product-discontinue.md",
        "archive_product": "skills/08-closure/08.2-product-archive.md",
    }


def test_shared_files_are_loaded_by_manifest():
    manifest = yaml.safe_load(
        (support.SKILLS_DIR / "MANIFEST.yaml").read_text(encoding="utf-8")
    )
    assert manifest["spec"] == "OFBiz-PRODUCT-CS-1.0"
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
        "catalogue",
        "pricing",
        "sourcing",
        "closure",
    }


def test_approval_tools_are_declared():
    source = (support.PRODUCT_DIR / "tools" / "ofbiz_tools.py").read_text(
        encoding="utf-8"
    )
    for tool_name in (
        "create_product",
        "create_product_price",
        "create_product_promo",
        "create_supplier_product",
        "update_product_average_cost",
        "discontinue_product",
        "archive_product",
    ):
        assert f'@tool("{tool_name}"' in source, f"{tool_name} is not a tool"


def test_approval_actions_match_the_document():
    support.bootstrap_path()
    import systemonedecition as routing

    assert routing._APPROVAL_ACTIONS == {
        "create_product",
        "create_product_price",
        "create_product_promo",
        "create_supplier_product",
        "update_product_average_cost",
        "discontinue_product",
        "archive_product",
    }


def test_interrupt_on_matches_the_document():
    source = (support.PRODUCT_DIR / "agent.py").read_text(encoding="utf-8")
    block = re.search(r"interrupt_on=\{(.*?)\}", source, re.S)
    assert block is not None, "agent.py must declare interrupt_on"
    keys = set(re.findall(r'"([a-z_]+)":\s*True', block.group(1)))
    assert keys == {
        "create_product_price",
        "create_product_promo",
        "update_product_average_cost",
        "discontinue_product",
        "archive_product",
    }


def test_guard_rules_documented_in_shared_file():
    text = (support.SKILLS_DIR / "_shared" / "02-guard-rails.md").read_text(
        encoding="utf-8"
    )
    for rule in (
        "R-PROD-001",
        "R-PROD-002",
        "R-PROD-003",
        "R-PROD-004",
        "R-PROD-005",
        "R-PROD-IMM",
        "R-PROD-000",
    ):
        assert rule in text


def test_service_substitutions_are_documented():
    text = (support.SKILLS_DIR / "assets" / "product-domain.md").read_text(
        encoding="utf-8"
    )
    for marker in (
        "createProductPrice",
        "createProductAverageCost",
        "createProductGlAccount",
        "product_promo_code",
        "product_attribute",
        "rejected",
    ):
        assert marker in text


def test_terminal_status_key_is_documented():
    text = (support.PRODUCT_DIR / ".env.example").read_text(encoding="utf-8")
    assert "PRODUCT_TERMINAL_STATUSES" in text
    assert "PROD_PRICE_TOLERANCE" in text
    assert "QDRANT_COLLECTION=ofbiz_product_memories" in text


def test_landing_documents_exist():
    assert (support.PRODUCT_DIR / "README.md").exists()
    assert (support.PRODUCT_DIR / "GENERATION_REPORT.md").exists()

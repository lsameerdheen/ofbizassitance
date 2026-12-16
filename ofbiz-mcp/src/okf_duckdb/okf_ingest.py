"""okf_ingest.py — ingest an OKF bundle into a portable DuckDB catalog."""
from __future__ import annotations

import hashlib
import json
import logging
import re
import os
from datetime import date
from pathlib import Path
from typing import Optional

import duckdb
import frontmatter
import pandas as pd

from .okf_store import Entry, Storage

logger = logging.getLogger(__name__)

LINK_RE = re.compile(r'\[([^\]]+)\]\(([^)]+\.md)\)')

SCHEMA = """
CREATE TABLE IF NOT EXISTS docs (
    rel_path      VARCHAR PRIMARY KEY,
    title         VARCHAR,
    type          VARCHAR,
    domain        VARCHAR,
    description   VARCHAR,
    frontmatter   JSON,
    body          VARCHAR,
    body_preview  VARCHAR,
    word_count    INTEGER,
    size_bytes    INTEGER,
    etag          VARCHAR,
    content_hash  VARCHAR
);

CREATE TABLE IF NOT EXISTS doc_tags (
    rel_path VARCHAR,
    tag      VARCHAR,
    PRIMARY KEY (rel_path, tag)
);

CREATE TABLE IF NOT EXISTS edges (
    src_path   VARCHAR,
    dst_raw    VARCHAR,
    dst_path   VARCHAR,
    label      VARCHAR,
    section    VARCHAR,
    resolved   BOOLEAN
);

CREATE TABLE IF NOT EXISTS validation (
    rel_path  VARCHAR,
    severity  VARCHAR,
    rule      VARCHAR,
    message   VARCHAR
);

CREATE TABLE IF NOT EXISTS log_entries (
    entry_date  DATE,
    kind        VARCHAR,
    message     VARCHAR,
    raw_line    VARCHAR
);

CREATE TABLE IF NOT EXISTS bundle_meta (
    key   VARCHAR PRIMARY KEY,
    value VARCHAR
);

CREATE INDEX IF NOT EXISTS idx_docs_type   ON docs(type);
CREATE INDEX IF NOT EXISTS idx_docs_domain ON docs(domain);
CREATE INDEX IF NOT EXISTS idx_tags_tag    ON doc_tags(tag);
CREATE INDEX IF NOT EXISTS idx_edges_src   ON edges(src_path);
CREATE INDEX IF NOT EXISTS idx_edges_dst   ON edges(dst_path);
"""


def _sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def _infer_domain(rel_path: str, meta: dict) -> Optional[str]:
    domain_name =  os.path.basename(rel_path).replace(".md","").replace("-","_") 
    print(domain_name)
    #if meta.get("domain"):
    #    return meta["domain"]
    #parts = rel_path.split("/")
    #if len(parts) >= 2 and parts[0] == "domains":
    #    return Path(parts[1]).stem
    return domain_name


def _parse(raw: bytes, rel_path: str) -> dict:
    post = frontmatter.loads(raw.decode("utf-8", errors="replace"))
    meta = dict(post.metadata or {})

    tags = meta.get("tags") or []
    if isinstance(tags, str):
        tags = [t.strip() for t in tags.replace(";", ",").split(",") if t.strip()]
    tags = sorted({str(t) for t in tags})

    body = post.content or ""
    return {
        "rel_path": rel_path,
        "title": meta.get("title") or Path(rel_path).stem,
        "type": meta.get("type"),
        "domain": _infer_domain(rel_path, meta),
        "description": meta.get("description") or "",
        "frontmatter": json.dumps(meta, default=str),
        "body": body,
        "body_preview": body[:300].replace("\n", " ").strip(),
        "word_count": len(body.split()),
        "size_bytes": len(raw),
        "tags": tags,
    }


def _extract_edges(rel_path: str, body: str, known: set[str]) -> list[dict]:
    edges = []
    section = ""
    for line in body.splitlines():
        s = line.lstrip()
        if s.startswith("# "):
            section = s[2:].strip()
        elif s.startswith("## "):
            section = s[3:].strip()
        elif s.startswith("### "):
            section = s[4:].strip()

        for m in LINK_RE.finditer(line):
            label, target = m.group(1), m.group(2).strip()
            t = target.lstrip("/").removeprefix("./")
            dst = None
            if t in known:
                dst = t
            else:
                base = Path(rel_path).parent.as_posix()
                if base not in ("", "."):
                    cand = (Path(base) / t).as_posix()
                    if cand in known:
                        dst = cand
                if dst is None:
                    name = Path(t).name
                    for k in known:
                        if Path(k).name == name:
                            dst = k
                            break
            edges.append({
                "src_path": rel_path,
                "dst_raw": target,
                "dst_path": dst,
                "label": label,
                "section": section,
                "resolved": dst is not None,
            })
    return edges


def _validate(doc: dict) -> list[dict]:
    findings = []
    if not doc.get("type"):
        findings.append({"rel_path": doc["rel_path"], "severity": "error",
                         "rule": "missing_type", "message": "frontmatter.type is required"})
    if not doc.get("title"):
        findings.append({"rel_path": doc["rel_path"], "severity": "warning",
                         "rule": "missing_title", "message": "frontmatter.title is recommended"})
    if not doc.get("description"):
        findings.append({"rel_path": doc["rel_path"], "severity": "info",
                         "rule": "missing_description",
                         "message": "frontmatter.description is recommended"})
    return findings


def _parse_log(text: str) -> list[dict]:
    """Parse the OKF log.md into dated entries."""
    entries = []
    current_date: date | None = None
    for line in text.splitlines():
        s = line.strip()
        m = re.match(r"^##\s+(\d{4}-\d{2}-\d{2})", s)
        if m:
            current_date = date.fromisoformat(m.group(1))
            continue
        m = re.match(r"^\*\s+\*\*([^*]+)\*\*:\s*(.+)$", s)
        if m and current_date:
            entries.append({
                "entry_date": current_date,
                "kind": m.group(1).strip().lower(),
                "message": m.group(2).strip(),
                "raw_line": s,
            })
        elif m:
            entries.append({
                "entry_date": None,
                "kind": m.group(1).strip().lower(),
                "message": m.group(2).strip(),
                "raw_line": s,
            })
    return entries


class OKFCatalogBuilder:
    """Builds and incrementally refreshes the DuckDB catalog."""

    def __init__(self, storage: Storage, db_path: str, lazy_bodies: bool = False):
        self.storage = storage
        self.db_path = db_path
        self.lazy_bodies = lazy_bodies
        self.con = duckdb.connect(db_path)
        self.con.execute(SCHEMA)

    # ---- public ---------------------------------------------------------
    def refresh(self) -> dict:
        stats = {"added": 0, "updated": 0, "removed": 0, "unchanged": 0}
        current = self.storage.scan()

        existing = {
            row[0]: (row[1] or "")
            for row in self.con.execute("SELECT rel_path, etag FROM docs").fetchall()
        }
        
        # removals
        for rel in set(existing) - set(current):
            for tbl, col in (("docs", "rel_path"), ("doc_tags", "rel_path"),
                             ("edges", "src_path"), ("validation", "rel_path")):
                self.con.execute(f"DELETE FROM {tbl} WHERE {col} = ?", (rel,))
            stats["removed"] += 1

        # upserts
        new_docs, new_tags, new_edges, new_val = [], [], [], []
        known = set(current)
        for rel, entry in current.items():
            if existing.get(rel) == entry.etag:
                stats["unchanged"] += 1
                continue
            raw = self.storage.read(rel)
            doc = _parse(raw, rel)
            doc["etag"] = entry.etag
            doc["content_hash"] = _sha256(raw)
            if self.lazy_bodies:
                doc["body"] = ""      # fetched on demand via get_doc
                doc["body_preview"] = doc["body_preview"]
            new_docs.append(doc)
            for t in doc["tags"]:
                new_tags.append({"rel_path": rel, "tag": t})
            new_edges.extend(_extract_edges(rel, doc["body"] if not self.lazy_bodies else
                                            self.storage.read(rel).decode("utf-8", "replace"),
                                            known))
            new_val.extend(_validate(doc))
            stats["updated" if rel in existing else "added"] += 1

        if new_docs:
            self._delete_for_paths([d["rel_path"] for d in new_docs])
            self._bulk_insert("docs", new_docs,
                              ["rel_path","title","type","domain","description",
                               "frontmatter","body","body_preview","word_count",
                               "size_bytes","etag","content_hash"])
            if new_tags:
                self.con.execute("INSERT INTO doc_tags SELECT rel_path, tag FROM new_tags_df") \
                    if False else self._bulk_insert("doc_tags", new_tags, ["rel_path","tag"])
            if new_edges:
                self._bulk_insert("edges", new_edges,
                                  ["src_path","dst_raw","dst_path","label","section","resolved"])
            if new_val:
                self._bulk_insert("validation", new_val,
                                  ["rel_path","severity","rule","message"])

        # log.md
        if "log.md" in current:
            raw = self.storage.read("log.md")
            entries = _parse_log(raw.decode("utf-8", "replace"))
            self.con.execute("DELETE FROM log_entries")
            if entries:
                self._bulk_insert("log_entries", entries,
                                  ["entry_date","kind","message","raw_line"])

        # index.md
        if "index.md" in current:
            raw = self.storage.read("index.md")
            self.con.execute(
                "INSERT OR REPLACE INTO bundle_meta VALUES ('index_md', ?)",
                (raw.decode("utf-8", "replace"),))

        self.con.execute(
            "INSERT OR REPLACE INTO bundle_meta VALUES ('last_refresh', ?)",
            (pd.Timestamp.utcnow().isoformat(),))
        self.con.commit()
        logger.info("OKF DuckDB refresh: %s", stats)
        return stats

    # ---- internals ------------------------------------------------------
    def _delete_for_paths(self, paths: list[str]) -> None:
        if not paths:
            return
        self.con.executemany("DELETE FROM docs     WHERE rel_path = ?", [(p,) for p in paths])
        self.con.executemany("DELETE FROM doc_tags WHERE rel_path = ?", [(p,) for p in paths])
        self.con.executemany("DELETE FROM edges    WHERE src_path = ?", [(p,) for p in paths])
        self.con.executemany("DELETE FROM validation WHERE rel_path = ?", [(p,) for p in paths])

    def _bulk_insert(self, table: str, rows: list[dict], cols: list[str]) -> None:
        """Fastest path: pandas DataFrame → INSERT INTO ... SELECT * FROM df."""
        df = pd.DataFrame(rows)
        # enforce column order
        df = df[cols]
        self.con.register("_stage_df", df)
        col_list = ", ".join(cols)
        self.con.execute(f"INSERT INTO {table} ({col_list}) SELECT {col_list} FROM _stage_df")
        self.con.unregister("_stage_df")


def build_catalog_from_env() -> str:
    from .okf_store import build_storage_from_env
    storage = build_storage_from_env()
    db_path = os.getenv("OKF_DUCKDB", "./data/okf.duckdb")
    Path(db_path).parent.mkdir(parents=True, exist_ok=True)
    builder = OKFCatalogBuilder(storage, db_path,
                                lazy_bodies=os.getenv("OKF_LAZY_BODIES", "0") == "1")
    builder.refresh()
    builder.con.close()
    return db_path
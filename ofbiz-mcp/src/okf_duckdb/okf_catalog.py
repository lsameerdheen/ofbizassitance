"""okf_catalog.py — 15 OKF tools, implemented as DuckDB SQL."""
from __future__ import annotations

import json
import threading
from typing import Any, Optional

import duckdb


class OKFCatalog:
    """Thread-safe query layer over the OKF DuckDB file."""

    def __init__(self, db_path: str, read_only: bool = True):
        print("OKFCatalog init called")
        print("OKFCatalog init called - db_path: ",db_path)
        print("OKFCatalog init called - read_only: ",read_only)    
        self._local = threading.local()
        self.db_path = db_path
        self.read_only = read_only

    def _cursor(self) -> duckdb.DuckDBPyConnection:
        c = getattr(self._local, "cursor", None)
        if c is None:
            c = duckdb.connect(self.db_path, read_only=self.read_only).cursor()
            self._local.cursor = c
        return c

    # ── 1. list_tags ──────────────────────────────────────────────────────
    def list_tags(self) -> list[dict]:
        print("OKFCatalog list_tags called")  
        rows = self._cursor().execute("""
            SELECT tag, COUNT(*) AS count
            FROM doc_tags
            GROUP BY tag
            ORDER BY count DESC, tag ASC
        """).fetchall()
        print("OKFCatalog list_tags called",len(rows))  
        return [{"tag": t, "count": c} for t, c in rows]

    # ── 2. list_docs ──────────────────────────────────────────────────────
    def list_docs(self, tag: Optional[str] = None, type: Optional[str] = None,
                  domain: Optional[str] = None, prefix: Optional[str] = None,
                  limit: int = 100, offset: int = 0) -> dict:
        where, params = [], []
        if tag:
            where.append("d.rel_path IN (SELECT rel_path FROM doc_tags WHERE tag = ?)")
            params.append(tag)
        if type:
            where.append("d.type = ?"); params.append(type)
        if domain:
            where.append("d.domain = ?"); params.append(domain)
        if prefix:
            where.append("d.rel_path LIKE ?"); params.append(prefix + "%")

        where_sql = (" WHERE " + " AND ".join(where)) if where else ""
        cur = self._cursor()
        total = cur.execute(f"SELECT COUNT(*) FROM docs d{where_sql}", params).fetchone()[0]
        rows = cur.execute(f"""
            SELECT d.rel_path, d.title, d.type, d.domain, d.description,
                   COALESCE((SELECT list(tag) FROM doc_tags t WHERE t.rel_path = d.rel_path), []) AS tags,
                   d.body_preview
            FROM docs d{where_sql}
            ORDER BY d.rel_path
            LIMIT ? OFFSET ?
        """, [*params, limit, offset]).fetchall()
        items = [
            {"rel_path": r[0], "title": r[1], "type": r[2], "domain": r[3],
             "description": r[4], "tags": r[5], "body_preview": r[6]}
            for r in rows
        ]
        return {"items": items, "total": total, "limit": limit, "offset": offset}

    # ── 3. get_doc ────────────────────────────────────────────────────────
    def get_doc(self, path: Optional[str] = None, with_body: bool = True, domain: Optional[str] = None,) -> Any:
        cur = self._cursor()
        if path is None and domain is None:
            print("Called path and domain none block")
            # all domain docs at once
            rows = cur.execute("""
                SELECT rel_path, title, type, domain, description, frontmatter,
                       body, body_preview
                FROM docs WHERE type = 'OFBiz Domain'
                ORDER BY domain
            """).fetchall()
            docs = {}
            for r in rows:
                domain = r[3]
                docs[domain]  = {
                    "rel_path": r[0], "title": r[1], "type": r[2], "domain": r[3],
                    "description": r[4],
                    "frontmatter": json.loads(r[5]) if r[5] else {},
                    "body": r[6] if with_body else None,
                    #"body_preview": r[7],
                }
            return {"domains": docs, "count": len(docs)}
            
        print(f"Called {path} or {domain} is available block",path,domain)
        row = cur.execute("""
            SELECT rel_path, title, type, domain, description, frontmatter,
                   body, body_preview, word_count
            FROM docs WHERE domain = ? or rel_path = ?
        """, (domain,path)).fetchone()
        print("row fectched : ",row)
        if not row:
            raise KeyError(path)
        return {
            "rel_path": row[0], "title": row[1], "type": row[2], "domain": row[3],
            "description": row[4],
            "frontmatter": json.loads(row[5]) if row[5] else {},
            "body": row[6] if with_body else None,
            "body_preview": row[7], "word_count": row[8],
        }

    # ── 4. validate_doc ───────────────────────────────────────────────────
    def validate_doc(self, path: Optional[str] = None) -> dict:
        cur = self._cursor()
        if path:
            rows = cur.execute("""
                SELECT rel_path, severity, rule, message
                FROM validation WHERE rel_path = ?
                ORDER BY severity, rule
            """, (path,)).fetchall()
        else:
            rows = cur.execute("""
                SELECT rel_path, severity, rule, message
                FROM validation ORDER BY rel_path, severity, rule
            """).fetchall()
        findings = [{"rel_path": r[0], "severity": r[1], "rule": r[2], "message": r[3]}
                    for r in rows]
        summary = {"error": 0, "warning": 0, "info": 0}
        for f in findings:
            summary[f["severity"]] = summary.get(f["severity"], 0) + 1
        return {"findings": findings, "total": len(findings), "summary": summary}

    # ── 5. get_index ──────────────────────────────────────────────────────
    def get_index(self) -> dict:
        cur = self._cursor()
        idx = cur.execute("SELECT value FROM bundle_meta WHERE key = 'index_md'").fetchone()
        counts = cur.execute("""
            SELECT
              (SELECT COUNT(*) FROM docs)                                    AS docs,
              (SELECT COUNT(*) FROM docs WHERE type = 'OFBiz Domain')        AS domains,
              (SELECT COUNT(*) FROM docs WHERE type = 'OFBiz Table')         AS tables,
              (SELECT COUNT(DISTINCT tag) FROM doc_tags)                     AS tags,
              (SELECT COUNT(*) FROM edges)                                   AS edges,
              (SELECT COUNT(*) FROM edges WHERE NOT resolved)                AS broken_edges,
              (SELECT COUNT(*) FROM validation)                              AS findings
        """).fetchone()
        return {
            "index_md": idx[0] if idx else None,
            "stats": {"docs": counts[0], "domains": counts[1], "tables": counts[2],
                      "tags": counts[3], "edges": counts[4], "broken_edges": counts[5],
                      "findings": counts[6]},
        }

    # ── 6. get_log ────────────────────────────────────────────────────────
    def get_log(self, limit: int = 100) -> dict:
        rows = self._cursor().execute("""
            SELECT entry_date, kind, message, raw_line
            FROM log_entries ORDER BY entry_date DESC NULLS LAST, raw_line
            LIMIT ?
        """, (limit,)).fetchall()
        entries = [{"date": r[0].isoformat() if r[0] else None,
                    "kind": r[1], "message": r[2]} for r in rows]
        return {"entries": entries, "count": len(entries)}

    # ── 7. graph_concept ──────────────────────────────────────────────────
    def graph_concept(self, path: str, with_neighbours: bool = True) -> dict:
        doc = self.get_doc(path)
        cur = self._cursor()
        if with_neighbours:
            out_rows = cur.execute("""
                SELECT dst_path, dst_raw, label, section, resolved
                FROM edges WHERE src_path = ? ORDER BY dst_path
            """, (path,)).fetchall()
            in_rows = cur.execute("""
                SELECT src_path, label, section
                FROM edges WHERE dst_path = ? ORDER BY src_path
            """, (path,)).fetchall()
            doc["outgoing"] = [
                {"dst_path": r[0], "dst_raw": r[1], "label": r[2],
                 "section": r[3], "resolved": r[4]} for r in out_rows]
            doc["incoming"] = [
                {"src_path": r[0], "label": r[1], "section": r[2]} for r in in_rows]
        return doc

    # ── 8. graph_relationships ────────────────────────────────────────────
    def graph_relationships(self, path: Optional[str] = None,
                            direction: str = "both") -> dict:
        cur = self._cursor()
        out, inc = [], []
        if path is None or direction in ("out", "both"):
            q = "SELECT src_path, dst_path, dst_raw, label, section, resolved FROM edges"
            p = []
            if path:
                q += " WHERE src_path = ?"; p.append(path)
            out = [{"src": r[0], "dst": r[1], "dst_raw": r[2], "label": r[3],
                    "section": r[4], "resolved": r[5]}
                   for r in cur.execute(q, p).fetchall()]
        if path is None or direction in ("in", "both"):
            q = "SELECT src_path, dst_path, label, section FROM edges WHERE dst_path IS NOT NULL"
            p = []
            if path:
                q += " AND dst_path = ?"; p.append(path)
            inc = [{"src": r[0], "dst": r[1], "label": r[2], "section": r[3]}
                   for r in cur.execute(q, p).fetchall()]
        return {"outgoing": out, "incoming": inc,
                "out_count": len(out), "in_count": len(inc)}

    # ── 9. graph_trace ────────────────────────────────────────────────────
    def graph_trace(self, src: str, dst: str, max_depth: int = 6) -> dict:
        rows = self._cursor().execute("""
            WITH RECURSIVE paths AS (
                SELECT
                    dst_path      AS node,
                    [src_path, dst_path] AS path,
                    1             AS depth
                FROM edges
                WHERE src_path = ? AND resolved
                UNION ALL
                SELECT
                    e.dst_path,
                    p.path || e.dst_path,
                    p.depth + 1
                FROM paths p
                JOIN edges e ON e.src_path = p.node
                WHERE e.resolved
                  AND p.depth < ?
                  AND NOT list_contains(p.path, e.dst_path)
            )
            SELECT path, depth
            FROM paths
            WHERE node = ?
            ORDER BY depth, path
            LIMIT 5
        """, (src, max_depth, dst)).fetchall()
        return {
            "src": src, "dst": dst,
            "paths": [{"path": r[0], "depth": r[1]} for r in rows],
            "found": len(rows) > 0,
        }

    # ── 10. graph_search ──────────────────────────────────────────────────
    def graph_search(self, query: str, limit: int = 50) -> dict:
        like = f"%{query}%"
        rows = self._cursor().execute("""
            SELECT rel_path, title, type, domain, description
            FROM docs
            WHERE title ILIKE ? OR description ILIKE ? OR rel_path ILIKE ?
            ORDER BY
                CASE WHEN title ILIKE ? THEN 0 ELSE 1 END,
                rel_path
            LIMIT ?
        """, (like, like, like, like, limit)).fetchall()
        return {
            "query": query,
            "results": [{"rel_path": r[0], "title": r[1], "type": r[2],
                         "domain": r[3], "description": r[4]} for r in rows],
            "count": len(rows),
        }

    # ── 11. graph_integrity ───────────────────────────────────────────────
    def graph_integrity(self) -> dict:
        cur = self._cursor()
        broken = cur.execute("""
            SELECT src_path, dst_raw, label
            FROM edges WHERE NOT resolved
            ORDER BY src_path, dst_raw
        """).fetchall()
        orphans = cur.execute("""
            SELECT d.rel_path
            FROM docs d
            WHERE NOT EXISTS (SELECT 1 FROM edges e WHERE e.src_path = d.rel_path)
              AND NOT EXISTS (SELECT 1 FROM edges e WHERE e.dst_path = d.rel_path)
            ORDER BY d.rel_path
        """).fetchall()
        return {
            "broken_links": [{"src": r[0], "target": r[1], "label": r[2]} for r in broken],
            "orphans": [r[0] for r in orphans],
            "broken_count": len(broken),
            "orphan_count": len(orphans),
        }

    # ── 12. graph_coverage ────────────────────────────────────────────────
    def graph_coverage(self) -> dict:
        cur = self._cursor()
        domains = cur.execute("""
            SELECT domain, COUNT(*) AS docs,
                   COUNT(DISTINCT rel_path) FILTER (WHERE rel_path IN
                       (SELECT src_path FROM edges)) AS linked
            FROM docs
            WHERE domain IS NOT NULL
            GROUP BY domain ORDER BY domain
        """).fetchall()
        by_type = cur.execute("""
            SELECT type, COUNT(*) FROM docs GROUP BY type ORDER BY 2 DESC
        """).fetchall()
        return {
            "by_domain": [{"domain": d, "docs": n, "linked": l} for d, n, l in domains],
            "by_type": [{"type": t, "count": n} for t, n in by_type],
            "total_docs": sum(n for _, n, _ in domains),
        }

    # ── 13. graph_context ─────────────────────────────────────────────────
    def graph_context(self, path: str, depth: int = 2,
                      max_chars: int = 20000) -> dict:
        cur = self._cursor()
        rows = cur.execute("""
            WITH RECURSIVE neighbourhood AS (
                SELECT ?, 0 AS depth
                UNION ALL
                SELECT e.dst_path, n.depth + 1
                FROM neighbourhood n
                JOIN edges e ON e.src_path = n.depth_node
                WHERE false
            )
            SELECT 1 WHERE false
        """, (path,)).fetchall()  # placeholder to keep shape clear

        # BFS both directions, bounded
        visited = {path: 0}
        frontier = [path]
        for d in range(1, depth + 1):
            if not frontier:
                break
            next_frontier = []
            for node in frontier:
                for (nxt,) in cur.execute("""
                    SELECT dst_path FROM edges WHERE src_path = ? AND resolved
                    UNION
                    SELECT src_path FROM edges WHERE dst_path = ? AND resolved
                """, (node, node)).fetchall():
                    if nxt and nxt not in visited:
                        visited[nxt] = d
                        next_frontier.append(nxt)
            frontier = next_frontier

        # fetch docs in BFS order, budgeted
        ordered = sorted(visited.items(), key=lambda kv: (kv[1], kv[0]))
        chunks, used = [], 0
        for rel, d in ordered:
            row = cur.execute("""
                SELECT title, type, domain, body_preview, body
                FROM docs WHERE rel_path = ?
            """, (rel,)).fetchone()
            if not row:
                continue
            body = row[4] or row[3] or ""
            if used + len(body) > max_chars:
                body = body[: max_chars - used]
            used += len(body)
            chunks.append({"rel_path": rel, "depth": d, "title": row[0],
                           "type": row[1], "domain": row[2], "body": body})
            if used >= max_chars:
                break
        return {"centre": path, "depth": depth, "chunks": chunks,
                "chars_used": used, "nodes": len(chunks)}

    # ── 14. list_domains ──────────────────────────────────────────────────
    def list_domains(self) -> dict:
        rows = self._cursor().execute("""
            SELECT domain,
                   COUNT(*) AS docs,
                   COUNT(*) FILTER (WHERE type = 'OFBiz Table') AS tables
            FROM docs
            WHERE domain IS NOT NULL
            GROUP BY domain ORDER BY domain
        """).fetchall()
        return {"domains": [{"domain": d, "docs": n, "tables": t}
                            for d, n, t in rows],
                "count": len(rows)}

    # ── 15. list_tables ───────────────────────────────────────────────────
    def list_tables(self, domain: Optional[str] = None,
                    limit: int = 500, offset: int = 0) -> dict:
        cur = self._cursor()
        where = "WHERE type = 'OFBiz Table'"
        params: list[Any] = []
        if domain:
            where += " AND domain = ?"
            params.append(domain)
        total = cur.execute(f"SELECT COUNT(*) FROM docs {where}", params).fetchone()[0]
        rows = cur.execute(f"""
            SELECT rel_path, title, domain, description
            FROM docs {where}
            ORDER BY domain, rel_path
            LIMIT ? OFFSET ?
        """, [*params, limit, offset]).fetchall()
        return {
            "tables": [{"rel_path": r[0], "title": r[1], "domain": r[2],
                        "description": r[3]} for r in rows],
            "total": total, "limit": limit, "offset": offset,
        }
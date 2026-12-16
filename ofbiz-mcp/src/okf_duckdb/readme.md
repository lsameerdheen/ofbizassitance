# Run
Local folder, stdio (Claude Desktop)
bash
SET OKF_SOURCE=local
SET OKF_ROOT= ../../ofbiz-knowledge
SET OKF_DUCKDB=./data/duckdb/okf.duckdb
SET OKF_REFRESH_SECONDS=300

python server.py

# S3, Streamable HTTP
bash
SET OKF_SOURCE=s3
SET OKF_S3_BUCKET=my-okf-bucket
SET OKF_S3_PREFIX=ofbiz-okf/
SET AWS_REGION=us-east-1
SET OKF_TRANSPORT=http
SET OKF_PORT=8077
SET OKF_PATH=/mcp
SET OKF_DUCKDB=/var/lib/okf/okf.duckdb

python server.py
# MCP endpoint: http://<host>:8077/mcp
Claude Desktop config
json
{
  "mcpServers": {
    "ofbiz-okf": {
      "command": "python",
      "args": ["/absolute/path/to/server.py"],
      "env": {
        "OKF_SOURCE": "local",
        "OKF_ROOT": "/absolute/path/to/ofbiz-okf",
        "OKF_DUCKDB": "/absolute/path/to/data/okf.duckdb"
      }
    }
  }
}


# DuckDB-specific design decisions
Decision	Why
Single .duckdb file	Portable, copyable, mountable from object store — the lightweight store you asked for
Bulk load via INSERT INTO … SELECT * FROM df	DuckDB’s own docs confirm this is faster than the appender for DataFrame-resident data
Per-thread cursors	conn.cursor() is the documented pattern for concurrent reads on one DuckDB connection
read_only=True for the query layer	Prevents accidental writes during tool calls; the builder owns writes
Recursive CTE with NOT list_contains(path, …)	Cycle-safe graph traversal; DuckDB’s USING KEY CTE variant can further optimise accumulation
Optional FTS	Add INSTALL fts; LOAD fts; and PRAGMA create_fts_index('docs', 'rel_path', 'title', 'description', 'body') to enable BM25 ranking
Optional read_yaml_frontmatter	If you prefer a pure-SQL ingestion path, the community yaml extension reads markdown frontmatter directly: INSTALL yaml FROM community; LOAD yaml; SELECT title, tags FROM read_yaml_frontmatter('**/*.md')
Etags for incremental refresh	Local uses (mtime_ns, size), S3 uses ETag — only changed files are re-parsed
get_doc(None)	Returns all 12 domain docs in a single query (WHERE type = 'OFBiz Domain')
validate_doc(None)	Returns every validation finding in one query
J. Tool summary
#	Tool	Backing SQL
1	list_tags	GROUP BY tag on doc_tags
2	list_docs	Filtered docs + list(tag) subquery, paginated
3	get_doc	Single row, or all domain docs if path=None
4	validate_doc	validation table, filtered or full
5	get_index	bundle_meta.index_md + aggregate stats
6	get_log	log_entries ordered by date
7	graph_concept	Doc + outgoing/incoming edges
8	graph_relationships	edges filtered by direction
9	graph_trace	Recursive CTE with cycle detection
10	graph_search	ILIKE on title/description/path
11	graph_integrity	Broken edges + orphan docs
12	graph_coverage	Per-domain / per-type counts
13	graph_context	Bidirectional BFS, char-budgeted
14	list_domains	GROUP BY domain
15	list_tables	type = 'OFBiz Table', optional domain filter
K. Summary
DuckDB is the lightweight intermediate store: one .duckdb file, zero server, built once at startup and refreshed incrementally by etag.

All 15 tools are pure SQL — no repeated file parsing, no Python set intersections, no JSON snapshot reloads.

get_doc(None) returns all domain documents at once, as requested; validate_doc(None) validates the whole bundle.

Graph tools use DuckDB’s recursive CTEs with cycle detection; graph_context performs a bidirectional BFS with a character budget.

FastMCP exposes the 15 tools natively — stdio for Claude Desktop, HTTP at /mcp for remote clients.

Existing prior art validates the approach: okf-ingest loads OKF bundles into DuckDB okf_concept/okf_link/okf_validation tables, and frontmatter-mcp already serves DuckDB-backed markdown queries over MCP.


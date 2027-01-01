# Enterprise Capabilities Spec

Covers proactive notifications, scheduling, templates, bulk ops, delegation/SLA, KPI digests, anomaly detection, comparisons, connector marketplace, offline mode, export governance, prompt library, conversation analytics, and action log.

## 1. Proactive notifications & alert rules
- Commands: `alerts`, `alert_rule_create`, `alert_rule_delete`, `notifications`.
- Data source: live OFBiz signals (`load_live_alerts`) + stored rules in `enterprise_ops.json`.
- UI: Enterprise Hub > Alerts; notification bell/count; plain-English alert details.

## 2. Scheduled/recurring queries
- Commands: `schedule_create`, `schedule_list`, `schedule_toggle`.
- Delivery options: `in_app`, `chat`, `outbox`, `email` (stored delivery metadata; outbox/in-app recorded locally).
- Runs through existing assistant controller (`_scheduled_controller`) so routing/guardrails apply.

## 3. Conversation templates / saved workflows
- UI templates stored in localStorage; parameterized `{{orderId}}` prompts open AttributeFormPopup.
- Server templates also supported (`template_save/list/delete`) for assistant-side reuse.

## 4. Feedback loop
- Command: `feedback` (`up|down`, optional comment). Stored in metrics and enterprise ops state.

## 5. Data lineage / explainability
- Every response decorated with `lineage` (request, route, decision, services, entities, redaction, evidence).
- Commands: `lineage_recent`, `lineage_explain` (or “Explain data lineage” button).

## 6. Cross-domain join queries
- Natural language: “compare/join/correlate…” routed to `_cross_domain_join` which orchestrates domain agents and returns a joined structured table.

## 7. Bulk operations
- Commands: `bulk_preview`, `bulk_execute`.
- Guardrails: role max bulk limits, preview before execute, rollback summary recorded.
- UI: Governance tab bulk preview box.

## 8. Approval delegation & SLA tracking
- Commands: `delegate`, `delegations`.
- Stores assignee, due time, status; SLA summary in Tickets/Governance.

## 9. KPI digest/report
- Command/intent: `kpi_report` or “KPI digest / executive summary”.
- Returns plain-English digest + structured KPI table.

## 10. Anomaly detection + review queue
- Commands: `anomaly_scan`, `anomaly_review`.
- Scans live alerts for critical/warning signals; queue supports acknowledged/escalated/resolved.

## 11. Comparison queries
- Command/intent: `comparison` or “compare X vs Y”.
- Runs both lookups via assistant routing and returns plain-English comparison + structured rows.

## 12. Admin connector marketplace
- Command: `connectors` (admin only; non-admin denied).
- Catalog includes OFBiz MCP, Knowledge MCP, LiteLLM, OpenObserve, Email/Outbox; enable/disable persisted.

## 13. Offline/mobile mode
- UI toggle “Offline Mode / Go Online”.
- Offline banner shows stale cached state; send is blocked with clear notice; no live calls made.

## 14. Export governance
- Command: `export_governed`.
- Adds watermark header, SHA-256, audit record; UI can download governed CSV.

## 15. Role-based prompt library
- `PROMPT_LIBRARY` filtered by role; shown in Enterprise Hub Templates/Governance.

## 16. Conversation analytics
- Command: `analytics` plus enterprise action metrics.
- Admin sees action distribution; OpenObserve query shown for grouped logs.

## 17. Assistant action log
- Command: `action_log`; stored by `EnterpriseOps.log_action`.
- UI Action Log tab shows chronological action/role/status/detail.
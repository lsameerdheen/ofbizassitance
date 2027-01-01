# Structured Results Popup Spec

## Trigger
- Assistant response includes `structured_data` (`title`, `subject`, `columns[]`, `rows[]`, `count`).
- Chat shows only a plain-English summary and a “View … records” button; raw JSON is never rendered in chat.

## UI
- Modal dialog titled by subject (`Sales Orders`, `Pending AR Invoices`, etc.).
- Controls: text filter, per-column filter (select when low-cardinality), rows-per-page, Previous/Next, page indicator.
- Table: sortable columns (`aria-sort`), sticky header, row drill-down click.
- Actions: Export CSV, Governed Export (watermarked/audited via assistant command), Close.

## Drill-Down
- Selecting a row opens a details panel with all fields.
- “Ask assistant about this record” sends a plain-English follow-up query containing the selected record ID(s).

## Accessibility
- `role="dialog" aria-modal="true" aria-label=<title>`.
- Escape closes; focus-visible on controls; buttons meet target-size minimum.
- Empty state: “No records match the current filters.” 

## Data Governance
- Export action can route through assistant `/chat` command `export_governed` for watermark + audit record.
- Client CSV export remains available for convenience; governed export is the audited path.
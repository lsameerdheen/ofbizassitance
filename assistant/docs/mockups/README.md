# High-Fidelity Mockups (OFBiz Assistant)

These mockups describe the redesigned assistant UI. They are implemented by `ofbiz-agent-frontend/src/ofbiz_agent_chat.tsx` and companion components.

## 1. Desktop Chat (Dark Theme)
- **Header:** OFBiz Assistant Portal, session/user, role selector, theme selector, accessibility profile, language, Speak Query, Mute/Unmute Speaker, Enterprise Hub, Help, Escalate, Offline Mode, Transcript, Inspect Payload, Clear, Sign Out.
- **Left rail:** Session Info; Governance & Confirmation (role, max bulk, require-confirmation toggle, read-aloud preference); Document Attachment; Quick Operations (role-filtered).
- **Main chat:** plain-English message bubbles; per-message "Read aloud / Stop reading"; confirmation preview card; structured-data button; inline single-value form; audit/lineage expandable details; feedback Yes/No.
- **Composer:** editable input, completion suggestions, Send. STT lands text in composer for review.

## 2. Structured Results Popup
- Modal over chat with subject headline (e.g. "Sales Orders").
- Toolbar: search filter, per-column filters, rows-per-page, Governed Export, Export CSV, Close.
- Sortable table with sticky header, pagination footer.
- Row drill-down panel: selected record fields + "Ask assistant about this record".

## 3. Multi-Value Attribute Form Popup
- Modal titled by requested operation (e.g. "Create Purchase Request").
- Two+ labeled fields (text/select/date), required markers, validation errors.
- Actions: Cancel, "Submit and say done". Submission becomes plain-English chat answer.

## 4. Enterprise Hub
- Tabs: Alerts, Schedules, Tickets, Analytics, Templates, Governance, Action Log.
- Alerts: live OFBiz alerts + rule creation + notifications.
- Schedules: recurring query, interval, delivery option (in-app/chat/outbox/email).
- Tickets: handoff queue + delegate with SLA.
- Analytics: requests/errors/feedback/confirmations/domain distribution/admin action analytics/OpenObserve query.
- Governance: bulk preview, comparison, KPI digest, lineage explain, anomaly review queue, governed export, accessibility/language, connector marketplace.
- Action Log: chronological table.

## 5. Mobile Layout
- Header collapses into Menu toggle; controls wrap.
- Chat remains primary; left rail opens as stacked section.
- Popups full-width with scroll; touch targets >= 44px.

## 6. Accessibility / High Contrast
- High-contrast theme: black background, white text/borders, yellow accent, cyan focus.
- Low-vision profile: larger font scale and high-contrast defaults.
- Reduced-motion profile disables transitions.

## Color/Type Tokens
- Dark: bg #0b1220, surface #111c2e, text #eef4ff, accent #38bdf8, focus #fbbf24.
- Light: bg #f1f5fb, surface #ffffff, text #0f1c2e, accent #0369a1, focus #9a3412.
- High contrast: bg #000, surface #000, text #fff, accent #ffe600, focus #00ffff.
- Font: system UI stack; base 15px * profile scale.

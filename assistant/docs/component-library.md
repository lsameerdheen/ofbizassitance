# OFBiz Assistant Enterprise Component Library

All components are assistant-only UI surfaces (`/auth`, `/refresh`, `/chat` to `http://localhost:8087`) and never expose raw structured JSON payloads in chat.

## 1. `ChatComposer` (speech-to-query + editable transcription)
- **Purpose:** primary natural-language input with speech dictation and completion suggestions.
- **Props:** `value`, `suggestions[]`, `disabled`, `onChange`, `onSubmit`, `onSpeakQuery`, `onMuteToggle`, `muted`.
- **Behavior:** microphone fills composer with editable transcript; user reviews before sending; `Send` is icon/label accessible; completion suggestions are keyboard-focusable.
- **Accessibility:** `aria-label="Ask OFBiz assistant"`, visible focus, no keyboard trap, suggestion list uses `role="listbox"`.

## 2. `ReadAloudControl`
- **Purpose:** one-time read-aloud consent and per-message playback.
- **Props:** `consent` (`ask_once|auto|off`), `speakingIndex`, `onAllow`, `onDeny`, `onReadMessage(message,index)`, `onStop`.
- **Behavior:** first assistant response asks “May I read the response aloud?” once; choice persisted in `localStorage` (`ofbiz_assistant_preferences_v1`); approval dialogs never trigger speech.
- **Accessibility:** explicit Yes/No buttons, `aria-live="polite"` status, per-message “Read aloud / Stop reading” button.

## 3. `StructuredDataPopup`
- **File:** `ofbiz-agent-frontend/src/components/StructuredDataPopup.jsx`
- **Purpose:** dedicated popup for records/tables.
- **Props:** `dataset {title,subject,columns,rows,count}`, `onClose`, `onGovernedExport`, `onDrillDown`.
- **Behavior:** subject headline, text filter, column filters, sortable columns, pagination, CSV export, governed export hook, drill-down row details and “Ask assistant about this record”.
- **Accessibility:** `role="dialog" aria-modal="true"`, Escape closes, keyboard-operable controls, table headers use `aria-sort`.

## 4. `AttributeFormPopup` (multi-value only)
- **File:** `ofbiz-agent-frontend/src/components/AttributeFormPopup.jsx`
- **Purpose:** collect multiple requested attributes before continuing a query.
- **Props:** `spec {title,fields[],submitLabel,messagePrefix}`, `onSubmit(answer)`, `onClose`.
- **Behavior:** opens only when 2+ fields are needed or for explicit templates; submitted values become the user’s plain-English answer (`Done. ...`).
- **Accessibility:** labeled inputs/selects, required-field validation, Escape closes.

## 5. `SingleValueInline`
- **File:** `ofbiz-agent-frontend/src/components/SingleValueInline.jsx`
- **Purpose:** answer one missing attribute inline (never a popup).
- **Props:** `spec`, `disabled`, `onSubmit`.
- **Behavior:** renders one input/select near the assistant message; submit sends a plain-English value.

## 6. `ConfirmationCard`
- **File:** `ofbiz-agent-frontend/src/components/ConfirmationCard.jsx`
- **Purpose:** preview/confirm create/update/delete/approve actions.
- **Props:** `spec {title,preview,domain,operation,risk}`, `disabled`, `onConfirm`, `onDiscard`.
- **Behavior:** destructive intents always preview; normal writes preview when confirmation mode is enabled.

## 7. `EnterprisePanel`
- **File:** `ofbiz-agent-frontend/src/components/EnterprisePanel.jsx`
- **Purpose:** tabs for Alerts, Schedules, Tickets, Analytics, Templates, Governance, Action Log.
- **Props:** alerts/tickets/analytics/templates/capabilities + command callbacks.
- **Behavior:** role-aware proactive alerts, recurring query scheduling/delivery, delegation/SLA, anomaly review queue, KPI digest, comparison, lineage explain, governed export, connector marketplace (admin), accessibility profile/language actions.

## 8. `RoleGuardedQuickActions`
- **Purpose:** predefined frequent-operation buttons.
- **Props:** `role`, `actions[] {label,prompt,operation,icon}`, `onRun`.
- **Behavior:** buttons hidden/disabled by role permission (`guest` read catalog only; `viewer` read/export; `operator` no bulk/delete/admin; `manager/admin` approvals/bulk/delegation as configured).

## 9. `SuggestionChips` + `ContextualHelp`
- **Purpose:** permission-aware suggestions and capability help.
- **Behavior:** suggestions come from assistant `suggestions` payload and local role-aware builder; help explains capabilities, role limits, and how to use voice/forms/popups.

## 10. `OfflineStaleBanner`
- **Purpose:** mobile/offline resilience indicator.
- **Behavior:** when offline mode is active, banner states “cached conversation / stale data / reconnect to send live requests”; no live OFBiz calls made.

## Design Tokens
- CSS variables in `ofbiz-agent-frontend/src/index.css`: `--ofbiz-bg/surface/surface-2/border/text/muted/accent/accent-text/focus`.
- Themes: dark, light, high-contrast. Profiles: default, low_vision, high_contrast, calm.
- Minimum touch target 36px (44px in touch mode), visible focus ring, reduced-motion support.
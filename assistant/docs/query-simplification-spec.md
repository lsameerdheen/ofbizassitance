# Query Simplification & Contextual Help Spec

## Query Simplification
- User can ask: “Simplify …”, “make this simpler”, “plain English”, “rephrase”.
- Assistant detects intent (`/chat` in `assistant/ofbizassistant.py`) and returns a simplified plain-English query suggestion.
- No payloads/JSON shown; response is a short sentence with the simplified query.

## Completion Suggestions
- Composer shows suggestions after 2+ characters.
- Sources: role-aware prompt library + saved templates + local common operations.
- Suggestions are filtered by role permissions (`ROLE_PERMISSIONS` / `buildSuggestions`).

## Permission-Aware Suggestions
- Guest/viewer do not receive create/approve/bulk/delete suggestions.
- Manager/admin receive approval/bulk/delegation suggestions.

## Contextual Help
- **Help** button posts a contextual capabilities summary in chat (role, max bulk, available operations, where to find alerts/schedules/templates/lineage/action log).
- Inline helper text explains voice, mute, read-aloud consent, structured popup, and multi-value form behavior.

## Error/Empty-State Guidance
- Missing permission: plain-English denial with role.
- No structured rows: “No records match the current filters.”
- Offline: stale-data banner and reconnect instruction.
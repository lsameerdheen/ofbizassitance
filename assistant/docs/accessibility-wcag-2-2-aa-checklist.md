# WCAG 2.2 AA Checklist (OFBiz Assistant)

## Perceivable
- [x] Text and controls use theme tokens with AA contrast in dark/light/high-contrast modes (`src/index.css`).
- [x] Non-text focus indicator is visible (`:focus-visible` 3px outline, high-contrast focus color).
- [x] Information is not color-only: alerts include severity text, stale state includes text banner, guardrails include labels.
- [x] Layout is responsive/mobile-friendly (`max-w-7xl`, responsive grid, mobile Menu toggle, touch target min-height).
- [x] Reflow supported by stacked mobile layout and scrollable dialogs/tables.
- [x] Status messages announced with `aria-live="polite"` / `role="status"` / `role="alert"`.

## Operable
- [x] All functions keyboard-operable (buttons, selects, dialog controls, composer, quick actions, table sort/pagination).
- [x] No keyboard trap: dialogs close via Close button and Escape.
- [x] Skip link provided (`Skip to conversation`).
- [x] Focus appearance enhanced (2.2 Focus Appearance) via thick contrasting outline.
- [x] Target size minimum 24px+; touch mode uses 44px minimum.
- [x] Reduced motion supported (`prefers-reduced-motion` and calm profile).

## Understandable
- [x] Plain-English chat responses; no raw structured payloads in chat.
- [x] Clear labels for role/theme/accessibility/language/read-aloud/attachment controls.
- [x] Error prevention for risky actions: confirmation preview before create/update/delete/approve.
- [x] Form validation messages for required fields (`AttributeFormPopup`).
- [x] Consistent navigation: Enterprise Hub tabs, predictable Close/Submit/Cancel labels.
- [x] Help available in context (“Help” button + contextual help message).

## Robust
- [x] Semantic landmarks/roles: `role="dialog"`, `aria-modal`, `aria-label`, `aria-live`, `role="tablist/tab"`, `aria-sort`.
- [x] Name/role/value exposed for selects/buttons/inputs.
- [x] Speech features degrade gracefully when Web Speech API unavailable.
- [x] Offline mode shows stale indicator and avoids live calls.

## Assistive Tech Notes
- Screen reader: message status uses polite live region; dialogs named; table has headers and sort state.
- Keyboard: Tab/Shift+Tab through controls; Enter/Space activates buttons; Escape closes popups/panels.
- Magnification/low vision: Low Vision profile increases font scale and contrast.
- Speech: dictation is editable before send; read-aloud consent asked once and persisted; per-message read/stop.

## Known Limits
- Web Speech API voice quality/availability is browser-dependent (Chromium best). UI remains fully usable without speech.
- Existing Vite starter `src/App.jsx` lint errors are pre-existing and not used by the assistant UI.
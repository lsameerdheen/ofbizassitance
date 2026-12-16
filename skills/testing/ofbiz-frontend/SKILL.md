---
name: test-ofbiz-frontend
description: >
  Vitest + Testing Library suite for ofbiz-agent-frontend. Use when changing
  ofbiz_agent_chat.tsx, App.jsx, the login gateway, mock mode, chat sending, or
  the payload inspector. Requires Node 22.22+ and npm.
---

# OFBiz frontend test skill

## Prerequisites

- Node.js **>= 22.22.2** (Vitest 5 and jsdom 31 both require it). Node is not
  guaranteed to be on PATH in every dev environment.
- Install once: `cd ofbiz-agent-frontend && npm install`.

## Run

```powershell
cd ofbiz-agent-frontend
npm test            # vitest run (CI mode)
npm run test:watch  # local watch mode
```

Or use the skill wrapper, which installs dependencies if missing:

```powershell
skills/testing/ofbiz-frontend/run.ps1   # Windows
sh skills/testing/ofbiz-frontend/run.sh # POSIX
```

Filter a file: `npm test -- src/__tests__/chat.test.jsx`.

## Layout

Tests live in `ofbiz-agent-frontend/src/__tests__/` because Vite resolves bare
imports (`react`, `@testing-library/*`) from the importer's directory. Keeping
specs outside the app would force brittle aliases. This skill folder is the
documented entry point and holds the runners.

| File | Subject |
| --- | --- |
| `config.test.js` | exported `DEFAULT_CONFIG`, `O2C_QUICK_PROMPTS`, `MOCK_BOT_RESPONSES` |
| `app.test.jsx` | `App` mounts the chat portal directly |
| `login.test.jsx` | login validation, Basic-auth POST, error surfaces, mock login, logout |
| `chat.test.jsx` | live payload/headers, error transcript, mock replies, tool-trace expansion, typing indicator, clear, payload inspector |

## Non-obvious constraints

- `src/test-setup.js` polyfills `Element.prototype.scrollIntoView`; the chat
  auto-scroll effect calls it on every message change.
- jsdom has no `speechSynthesis`, so TTS calls early-return. Do not assert on
  speech output.
- `DEFAULT_CONFIG` starts in live mode (`useMock: false`). The helper
  `loginWithMock()` flips the pre-login "Use Interactive Mock Mode" checkbox,
  so chat tests do not touch the network. Mock login waits 500 ms; mock replies
  wait 1200 ms, so use `findBy*` / `waitFor` with a 3000-4000 ms timeout.
- The send button is icon-only. Use `composerSendButton()` from
  `src/__tests__/helpers.jsx`, which finds `button[type="submit"]` inside the
  composer form, instead of guessing an accessible name.
- `fetch` is stubbed per test with `vi.stubGlobal`; `unstubGlobals: true` in
  `vite.config.js` resets it. Live-path tests queue auth and chat responses in
  order with `mockResolvedValueOnce`.
- `App.jsx` imports unused `hero.png` / react+vite logos and `App.css`; these
  must stay resolvable for the app-shell test.
- Vitest config lives in `vite.config.js` (`test.include` is limited to
  `src/__tests__/**/*.test.{js,jsx}`).

## Adding a test

Add a `*.test.jsx` under `src/__tests__/`, import the component directly
(`../ofbiz_agent_chat.tsx`), and prefer driving the UI over reaching into state.
Keep tests offline: no real FastAPI, OFBiz, or speech APIs.

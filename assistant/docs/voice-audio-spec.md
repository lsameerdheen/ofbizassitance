# Voice/Audio Interaction Spec

## Capabilities
- **Speech-to-query (STT):** Web Speech API (`SpeechRecognition` / `webkitSpeechRecognition`) via `src/voice.js`.
- **Read aloud (TTS):** `speechSynthesis` + `SpeechSynthesisUtterance`.
- **Graceful fallback:** when APIs are unavailable, buttons remain usable and chat works by text.

## STT Flow
1. User clicks **Speak Query**.
2. Browser recognition starts; interim/final transcript is written into the composer.
3. Final transcript is editable in the composer (user can modify before sending).
4. User may click **Send dictation** or edit then **Send**.
5. Errors (permission denied, unsupported, no speech) are shown in a visible status area.

## TTS Flow
1. Assistant response arrives.
2. If response is an approval/confirmation dialog, do not auto-read.
3. Read-aloud decision comes solely from the **Governance & audio → Read aloud** preference; no approval prompt is ever shown for a response:
   - `auto`: read the plain-English response immediately.
   - `off`: keep silent.
4. User can click per-message **Read aloud / Stop reading**.
5. **Mute Speaker** cancels active speech and suppresses auto-read until unmuted.
6. **Unmute** restores speech capability according to the saved preference.

## Persistence
- `localStorage` key: `ofbiz_assistant_preferences_v1`.
- Fields: `muted`, `readAloud`, `theme`, `accessibilityProfile`, `language`, `offline`.

## Safety/UX Rules
- Never read secrets/tokens.
- Do not auto-read approval dialogs.
- Read-aloud consent is asked once per saved preference, not on every response.
- Speech never blocks core chat actions; all actions remain keyboard/mouse/touch accessible.
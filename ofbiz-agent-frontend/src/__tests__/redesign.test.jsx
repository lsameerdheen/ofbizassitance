import { render, screen, waitFor } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest';
import ChatApp from '../ofbiz_agent_chat.tsx';
import { ACCESSIBILITY_PROFILES, PREF_STORAGE_KEY, buildSuggestions, shouldOpenFormPopup } from '../enterprise.js';
import { authPayload, chatInput, composerSendButton, jsonResponse, loginWithMock } from './helpers.jsx';

class MockUtterance {
  constructor(text) { this.text = text; MockUtterance.instances.push(this); }
}
MockUtterance.instances = [];
const synthesis = { speak: vi.fn((u) => MockUtterance.spoken.push(u.text)), cancel: vi.fn() };
MockUtterance.spoken = [];

async function loginLive(user, responses = []) {
  let idx = 0;
  fetch.mockImplementation(async () => {
    const body = responses[Math.min(idx++, responses.length - 1)] || { reply: 'Done.' };
    return jsonResponse(body);
  });
  render(<ChatApp />);
  await user.click(screen.getByRole('button', { name: /start authendicated/i }));
  await screen.findByText(/session: sess_ofbiz/i);
  return user;
}

describe('enterprise redesign: consent, themes, roles, and forms', () => {
  beforeEach(() => {
    window.localStorage.clear();
    MockUtterance.instances = [];
    MockUtterance.spoken = [];
    vi.stubGlobal('fetch', vi.fn());
    vi.stubGlobal('SpeechSynthesisUtterance', MockUtterance);
    const speech = { speak: vi.fn((u) => MockUtterance.spoken.push(u.text)), cancel: vi.fn() };
    vi.stubGlobal('speechSynthesis', speech);
    window.SpeechSynthesisUtterance = MockUtterance;
    Object.defineProperty(window, 'speechSynthesis', { value: speech, configurable: true, writable: true });
    synthesis.speak = speech.speak;
    synthesis.cancel = speech.cancel;
  });

  afterEach(() => {
    vi.unstubAllGlobals();
    delete window.speechSynthesis;
    delete window.SpeechSynthesisUtterance;
  });

  it('persists read-aloud preference and exposes per-message reading controls', async () => {
    const user = await loginWithMock();
    await user.selectOptions(screen.getByLabelText(/read aloud preference/i), 'auto');
    expect(JSON.parse(window.localStorage.getItem(PREF_STORAGE_KEY)).readAloud).toBe('auto');
    await user.type(chatInput(), 'check inventory');
    await user.click(composerSendButton());
    await screen.findByText(/450 units available/i, {}, { timeout: 4000 });
    const readButtons = screen.getAllByRole('button', { name: /read aloud|stop reading/i });
    expect(readButtons.length).toBeGreaterThan(0);
  });

  it('supports per-message read/stop reading with a persisted mute', async () => {
    const user = await loginWithMock();
    await user.selectOptions(screen.getByLabelText(/read aloud preference/i), 'off');
    await user.type(chatInput(), 'check inventory');
    await user.click(composerSendButton());
    await screen.findByText(/450 units available/i, {}, { timeout: 4000 });
    const read = screen.getAllByRole('button', { name: /read aloud/i }).at(-1);
    await user.click(read);
    expect(synthesis.speak.mock.calls.at(-1)?.[0].text).toMatch(/450 units available/i);
    const stop = screen.getAllByRole('button', { name: /stop reading/i }).at(-1);
    await user.click(stop);
    expect(synthesis.cancel).toHaveBeenCalled();

    await user.click(screen.getByRole('button', { name: /mute speaker/i }));
    expect(JSON.parse(window.localStorage.getItem(PREF_STORAGE_KEY)).muted).toBe(true);
    await user.click(screen.getByRole('button', { name: /unmute speaker/i }));
    expect(JSON.parse(window.localStorage.getItem(PREF_STORAGE_KEY)).muted).toBe(false);
  });

  it('filters predefined buttons by role and saves theme/accessibility profiles', async () => {
    const user = await loginLive(userEvent.setup(), [authPayload, { reply: 'Welcome.' }]);
    expect(screen.getByRole('button', { name: /^approve invoice$/i })).toBeInTheDocument();
    await user.selectOptions(screen.getByLabelText(/assistant role/i), 'guest');
    expect(screen.queryByRole('button', { name: /^approve invoice$/i })).not.toBeInTheDocument();
    expect(screen.queryByRole('button', { name: /^create order$/i })).not.toBeInTheDocument();
    expect(screen.getByRole('button', { name: /^product catalog$/i })).toBeInTheDocument();

    await user.selectOptions(screen.getByLabelText(/saved accessibility profile/i), 'low_vision');
    expect(document.documentElement.dataset.ofbizTheme).toBe('light');
    expect(JSON.parse(window.localStorage.getItem(PREF_STORAGE_KEY)).accessibilityProfile).toBe('low_vision');
    expect(ACCESSIBILITY_PROFILES.low_vision.highContrast).toBe(true);
    expect(buildSuggestions('guest')).toContain('list the product catalog for create order');
  });

  it('uses inline single-value inputs instead of a multi-value popup', async () => {
    const single = {
      title: 'Shipment Area',
      fields: [{ name: 'shipmentArea', label: 'Shipment Area', required: true, options: ['inbound', 'outbound'] }],
      submitLabel: 'Submit',
    };
    const user = await loginLive(userEvent.setup(), [
      authPayload,
      { reply: 'Which shipment area?', form_spec: single },
      { reply: 'Area recorded.' },
    ]);
    await user.type(chatInput(), 'check shipment area');
    await user.click(composerSendButton());
    expect(await screen.findByText(/which shipment area/i)).toBeInTheDocument();
    expect(screen.queryByRole('dialog', { name: 'Shipment Area' })).not.toBeInTheDocument();
    await user.selectOptions(screen.getByLabelText(/shipment area/i), 'outbound');
    await user.click(screen.getByRole('button', { name: /^submit$/i }));
    await waitFor(() => expect(fetch).toHaveBeenCalledTimes(3));
    expect(JSON.parse(fetch.mock.calls[2][1].body).message).toContain('Shipment Area=outbound');
    expect(shouldOpenFormPopup(single)).toBe(false);
  });
});

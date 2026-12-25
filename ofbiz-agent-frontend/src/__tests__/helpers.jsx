import { render, screen, waitFor } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import ChatApp from '../ofbiz_agent_chat.tsx'

/**
 * Render the app, switch it into Mock Mode through the pre-login API Config
 * modal, and sign in. Returns the user-event instance so callers can keep
 * driving the UI.
 *
 * The component creates a 500 ms mock JWT, so this is a real timer wait.
 * Kept in one place so the chat tests all start from the same authenticated
 * state without duplicating selectors.
 */
export async function loginWithMock(user = userEvent.setup()) {
  render(<ChatApp />)

  await user.click(screen.getByRole('button', { name: /api config/i }))
  await user.click(screen.getByRole('checkbox'))
  await user.click(screen.getByRole('button', { name: /^done$/i }))
  await user.click(screen.getByRole('button', { name: /start authendicated/i }))

  await waitFor(
    () => expect(screen.getAllByText(/mock demo mode/i).length).toBeGreaterThan(0),
    { timeout: 3000 },
  )

  return user
}

export function chatInput() {
  return screen.getByPlaceholderText(/ask ofbiz/i)
}

/** The send button is the only submit button inside the composer form. */
export function composerSendButton() {
  const form = chatInput().closest('form')
  return form.querySelector('button[type="submit"]')
}

export const authPayload = {
  response: {
    accesstoken: 'jwt-access-token',
    refreshtoken: 'jwt-refresh-token',
    authendicated: 'true',
  },
}

export function jsonResponse(body, init = {}) {
  return {
    ok: true,
    status: 200,
    statusText: 'OK',
    json: async () => body,
    text: async () => JSON.stringify(body),
    ...init,
  }
}

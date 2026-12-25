import { render, screen, waitFor } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { beforeEach, describe, expect, it, vi } from 'vitest'
import ChatApp from '../ofbiz_agent_chat.tsx'
import { authPayload, jsonResponse, loginWithMock } from './helpers.jsx'

const submit = () =>
  screen.getByRole('button', { name: /start authendicated/i })

describe('login gateway', () => {
  beforeEach(() => {
    vi.stubGlobal('fetch', vi.fn())
  })

  it('renders the portal before any session exists', () => {
    render(<ChatApp />)

    expect(
      screen.getByRole('heading', { name: /ofbiz ai agent portal/i }),
    ).toBeInTheDocument()
    expect(screen.getByPlaceholderText('e.g., admin')).toBeInTheDocument()
    expect(screen.getByPlaceholderText('Enter OFBiz password')).toBeInTheDocument()
    expect(submit()).toBeInTheDocument()
  })

  it('lets the operator retarget the endpoints before login', async () => {
    const user = userEvent.setup()
    render(<ChatApp />)

    await user.click(screen.getByRole('button', { name: /api config/i }))

    expect(
      screen.getByRole('heading', { name: /pre-login endpoint configuration/i }),
    ).toBeInTheDocument()
    expect(screen.getByDisplayValue('http://localhost:8089/auth')).toBeInTheDocument()
    expect(
      screen.getByDisplayValue('http://localhost:8089/refresh'),
    ).toBeInTheDocument()
    expect(screen.getByDisplayValue('http://localhost:8089/chat')).toBeInTheDocument()
    expect(screen.getByRole('checkbox')).not.toBeChecked()

    await user.click(screen.getByRole('button', { name: /^done$/i }))

    expect(
      screen.queryByRole('heading', { name: /pre-login endpoint configuration/i }),
    ).not.toBeInTheDocument()
    expect(fetch).not.toHaveBeenCalled()
  })

  it('retargets all three endpoints when the accounting domain is chosen', async () => {
    const user = userEvent.setup()
    render(<ChatApp />)

    await user.click(screen.getByRole('button', { name: /api config/i }))
    await user.selectOptions(
      screen.getByLabelText(/agent domain/i),
      'accounting',
    )

    expect(screen.getByDisplayValue('http://localhost:8091/auth')).toBeInTheDocument()
    expect(
      screen.getByDisplayValue('http://localhost:8091/refresh'),
    ).toBeInTheDocument()
    expect(screen.getByDisplayValue('http://localhost:8091/chat')).toBeInTheDocument()

    await user.click(screen.getByRole('button', { name: /^done$/i }))
    expect(screen.getByText('http://localhost:8091/auth')).toBeInTheDocument()
  })

  it('requires a username and never calls the network', async () => {    const user = userEvent.setup()
    render(<ChatApp />)

    await user.clear(screen.getByPlaceholderText('e.g., admin'))
    await user.click(submit())

    expect(
      screen.getByText(/please enter a valid ofbiz username/i),
    ).toBeInTheDocument()
    expect(fetch).not.toHaveBeenCalled()
  })

  it('requires a password and never calls the network', async () => {
    const user = userEvent.setup()
    render(<ChatApp />)

    await user.clear(screen.getByPlaceholderText('Enter OFBiz password'))
    await user.click(submit())

    expect(screen.getByText(/password is required/i)).toBeInTheDocument()
    expect(fetch).not.toHaveBeenCalled()
  })

  it('posts Basic auth to the OFBiz token endpoint and opens the chat', async () => {
    fetch.mockResolvedValueOnce(jsonResponse(authPayload))
    const user = userEvent.setup()
    render(<ChatApp />)

    await user.click(submit())

    await screen.findByText(/fastapi: http:\/\/localhost:8089\/chat/i)
    const [url, options] = fetch.mock.calls[0]
    expect(url).toBe('http://localhost:8089/auth')
    expect(options.method).toBe('POST')
    expect(options.headers.Authorization).toBe(
      `Basic ${btoa('admin:ofbiz')}`,
    )
    expect(screen.getAllByText('admin').length).toBeGreaterThan(0)
    expect(
      screen.getByRole('heading', { name: /session: sess_ofbiz_/i }),
    ).toBeInTheDocument()
  })

  it('surfaces a failed HTTP login without entering the chat', async () => {
    fetch.mockResolvedValueOnce({
      ok: false,
      status: 401,
      statusText: 'Unauthorized',
      text: async () => 'bad credentials',
    })
    const user = userEvent.setup()
    render(<ChatApp />)

    await user.click(submit())

    expect(
      await screen.findByText(/ofbiz auth http 401: bad credentials/i),
    ).toBeInTheDocument()
    expect(
      screen.queryByRole('heading', { name: /session: sess_ofbiz_/ }),
    ).not.toBeInTheDocument()
  })

  it('explains network/cert failures instead of leaking the exception', async () => {
    fetch.mockRejectedValueOnce(new TypeError('Failed to fetch'))
    const user = userEvent.setup()
    render(<ChatApp />)

    await user.click(submit())

    const message = await screen.findByText(/cannot reach http:\/\/localhost:8089\/auth/i)
    expect(message.textContent).toMatch(/mock mode/i)
  })

  it('rejects a successful response that has no token', async () => {
    fetch.mockResolvedValueOnce(jsonResponse({ response: {} }))
    const user = userEvent.setup()
    render(<ChatApp />)

    await user.click(submit())

    expect(
      await screen.findByText(/no token field was found/i),
    ).toBeInTheDocument()
  })

  it('enters mock mode and seeds a fresh authenticated session', async () => {
    const user = await loginWithMock()

    expect(screen.getByText(/welcome back/i)).toBeInTheDocument()
    expect(screen.getAllByText(/mock ofbiz token/i).length).toBeGreaterThan(0)
    expect(screen.getByText(/ofbiz session \(admin\)/i)).toBeInTheDocument()
    expect(user).toBeDefined()
    expect(fetch).not.toHaveBeenCalled()
  })

  it('signs out back to the login gateway', async () => {
    const user = await loginWithMock()

    await user.click(screen.getAllByTitle('Sign Out')[0])

    await waitFor(() =>
      expect(
        screen.getByRole('heading', { name: /ofbiz ai agent portal/i }),
      ).toBeInTheDocument(),
    )
  })
})

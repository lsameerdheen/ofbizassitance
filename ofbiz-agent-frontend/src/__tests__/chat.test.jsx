import { render, screen, waitFor } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { beforeEach, describe, expect, it, vi } from 'vitest'
import ChatApp from '../ofbiz_agent_chat.tsx'
import {
  authPayload,
  chatInput,
  composerSendButton,
  jsonResponse,
  loginWithMock,
} from './helpers.jsx'

const submitLogin = () =>
  screen.getByRole('button', { name: /start authendicated/i })

async function loginLive(user) {
  await user.click(submitLogin())
  await screen.findByText(/assistant api: http:\/\/localhost:8087\/chat/i)
}

describe('chat composer', () => {
  beforeEach(() => {
    vi.stubGlobal('fetch', vi.fn())
  })

  it('sends the OFBiz header set and renders the FastAPI reply', async () => {
    fetch
      .mockResolvedValueOnce(jsonResponse(authPayload))
      .mockResolvedValueOnce(
        jsonResponse({ response: 'Sales order SO-77 created', tools_used: [] }),
      )
    const user = userEvent.setup()
    render(<ChatApp />)
    await loginLive(user)

    await user.type(chatInput(), 'create order for C1002')
    await user.click(composerSendButton())

    expect(await screen.findByText('Sales order SO-77 created')).toBeInTheDocument()

    const [url, options] = fetch.mock.calls[1]
    expect(url).toBe('http://localhost:8087/chat')
    expect(options.method).toBe('POST')
    expect(options.headers['Content-Type']).toBe('application/json')
    expect(options.headers.ofbiztoken).toBe('jwt-access-token')
    expect(options.headers.authendicated).toBe('true')
    expect(options.headers.refreshtoken).toBe('jwt-refresh-token')

    const body = JSON.parse(options.body)
    expect(body.user_id).toBe('admin')
    expect(body.message).toBe('create order for C1002')
    expect(body.session_id).toMatch(/^sess_ofbiz_/)
  })

  it('reports a non-2xx FastAPI response in the transcript', async () => {
    fetch
      .mockResolvedValueOnce(jsonResponse(authPayload))
      .mockResolvedValueOnce({
        ok: false,
        status: 503,
        text: async () => 'backend down',
      })
    const user = userEvent.setup()
    render(<ChatApp />)
    await loginLive(user)

    await user.type(chatInput(), 'invoice status please')
    await user.click(composerSendButton())

    expect(await screen.findByText(/API Request Failed/)).toBeInTheDocument()
    expect(screen.getByText(/backend down/)).toBeInTheDocument()
  })

  it('ignores an empty submit and keeps the send button disabled', async () => {
    const user = await loginWithMock()

    expect(composerSendButton()).toBeDisabled()
    await user.click(composerSendButton())

    expect(fetch).not.toHaveBeenCalled()
    expect(
      screen.queryByText(/Consulting OFBiz Assistant/i),
    ).not.toBeInTheDocument()
  })
})

describe('mock chat mode', () => {
  beforeEach(() => {
    vi.stubGlobal('fetch', vi.fn())
  })

  it('answers a quick prompt and shows the tool trace', async () => {
    const user = await loginWithMock()

    await user.click(screen.getByRole('button', { name: /inventory check/i }))

    expect(
      await screen.findByText(/450 units available/i, {}, { timeout: 4000 }),
    ).toBeInTheDocument()
    expect(fetch).not.toHaveBeenCalled()

    const toolButton = screen.getByRole('button', {
      name: /assistant\.inventory\.check/i,
    })
    await user.click(toolButton)

    expect(screen.getByText(/Skill Parameters/)).toBeInTheDocument()
    expect(screen.getAllByText(/"sku": "SKU-9988"/).length).toBeGreaterThan(0)
    expect(screen.getByText(/available_qty/)).toBeInTheDocument()
  })

  it('classifies free text into the matching mock response', async () => {
    const user = await loginWithMock()

    await user.type(chatInput(), 'show me the invoice for INV-2024-8849')
    await user.click(composerSendButton())

    expect(
      await screen.findByText(/INVOICE_READY/, {}, { timeout: 4000 }),
    ).toBeInTheDocument()
  })

  it('shows a typing indicator while the mock turn is pending', async () => {
    const user = await loginWithMock()

    await user.type(chatInput(), 'check stock')
    await user.click(composerSendButton())

    expect(
      screen.getByText(/Consulting OFBiz Assistant/i),
    ).toBeInTheDocument()
    await screen.findByText(/450 units available/i, {}, { timeout: 4000 })
  })

  it('clears the transcript on demand', async () => {
    const user = await loginWithMock()

    await user.click(screen.getByTitle('Clear Chat History'))

    expect(screen.getByText('Conversation cleared.')).toBeInTheDocument()
  })

  it('exposes the outgoing payload in the inspector', async () => {
    const user = await loginWithMock()

    await user.click(screen.getByRole('button', { name: /inspect payload/i }))

    expect(
      screen.getByRole('heading', { name: /fastapi http payload inspector/i }),
    ).toBeInTheDocument()
    expect(screen.getByText(/Request Headers/)).toBeInTheDocument()
    expect(screen.getByText(/Active JSON Payload Body/)).toBeInTheDocument()

    await user.click(screen.getByRole('button', { name: /close inspector/i }))
    await waitFor(() =>
      expect(
        screen.queryByRole('heading', { name: /fastapi http payload inspector/i }),
      ).not.toBeInTheDocument(),
    )
  })
})

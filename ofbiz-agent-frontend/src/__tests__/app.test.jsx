import { render, screen } from '@testing-library/react'
import { describe, expect, it } from 'vitest'
import App from '../App.jsx'

describe('App shell', () => {
  it('mounts the OFBiz chat portal directly (no marketing page)', () => {
    render(<App />)

    expect(
      screen.getByRole('heading', { name: /ofbiz ai agent portal/i }),
    ).toBeInTheDocument()
    expect(
      screen.getByRole('button', { name: /start authendicated/i }),
    ).toBeInTheDocument()
  })
})

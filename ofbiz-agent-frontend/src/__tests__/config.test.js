import { describe, expect, it } from 'vitest'
import { QUICK_PROMPTS } from '../ofbiz_agent_chat.tsx'

describe('QUICK_PROMPTS (assistant-only UI)', () => {
  it('exports non-empty quick prompts for the assistant', () => {
    expect(Array.isArray(QUICK_PROMPTS)).toBe(true)
    expect(QUICK_PROMPTS.length).toBeGreaterThan(0)
  })

  it('gives every prompt a label, non-empty prompt, and icon', () => {
    for (const q of QUICK_PROMPTS) {
      expect(q.label).toBeTruthy()
      expect(q.prompt).toBeTruthy()
      expect(q.icon).toBeTruthy()
    }
  })

  it('includes shipment delay prompt used by routing demo', () => {
    const labels = QUICK_PROMPTS.map((q) => q.label)
    expect(labels).toContain('Shipment Delay')
  })
})

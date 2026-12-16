import { describe, expect, it } from 'vitest'
import {
  ACCOUNTING_QUICK_PROMPTS,
  AGENT_DOMAINS,
  DEFAULT_CONFIG,
  MOCK_BOT_RESPONSES,
  O2C_QUICK_PROMPTS,
  QUICK_PROMPTS_BY_DOMAIN,
  domainMeta,
  isAgentDomain,
  quickPromptsFor,
  urlsForDomain,
} from '../ofbiz_agent_chat.tsx'

describe('DEFAULT_CONFIG', () => {
  it('points at the three local endpoints the UI talks to', () => {
    expect(DEFAULT_CONFIG.apiUrl).toBe('http://localhost:8089/chat')
    expect(DEFAULT_CONFIG.ofbizAuthUrl).toBe('http://localhost:8089/auth')
    expect(DEFAULT_CONFIG.refreshUrl).toBe('http://localhost:8089/refresh')
  })

  it('defaults to the Order-to-Cash agent domain', () => {
    expect(DEFAULT_CONFIG.domain).toBe('orders')
    expect(AGENT_DOMAINS.orders.port).toBe(8089)
  })

  it('starts in live mode with JSON-body payloads and autoscroll', () => {
    expect(DEFAULT_CONFIG.useMock).toBe(false)
    expect(DEFAULT_CONFIG.payloadType).toBe('json_body')
    expect(DEFAULT_CONFIG.autoScroll).toBe(true)
  })

  it('seeds the OFBiz demo identity', () => {
    expect(DEFAULT_CONFIG.userId).toBe('admin')
    expect(DEFAULT_CONFIG.sessionId).toMatch(/^sess_ofbiz_/)
  })
})

describe('O2C_QUICK_PROMPTS', () => {
  it('exposes the four Order-to-Cash shortcuts', () => {
    expect(O2C_QUICK_PROMPTS.map((p) => p.label)).toEqual([
      'Check Inventory',
      'Create Sales Order',
      'Invoice Status',
      'Customer Credit',
    ])
  })

  it('gives every prompt an icon component and a non-empty prompt', () => {
    for (const item of O2C_QUICK_PROMPTS) {
      expect(typeof item.icon).not.toBe('undefined')
      expect(item.prompt.length).toBeGreaterThan(10)
    }
  })
})

describe('agent domains', () => {
  it('knows the generated per-domain agents', () => {
    expect(Object.keys(AGENT_DOMAINS)).toEqual([
      'orders',
      'accounting',
      'shipment',
      'facility_inventory',
      'party',
      'product',
      'marketing',
      'humanres',
      'content',
      'security',
      'workeffort',
      'other',
    ])
    expect(AGENT_DOMAINS.accounting).toEqual({ label: 'Accounting', port: 8091 })
    expect(AGENT_DOMAINS.shipment).toEqual({ label: 'Shipment', port: 8092 })
    expect(AGENT_DOMAINS.facility_inventory).toEqual({
      label: 'Facility & Inventory',
      port: 8093,
    })
    expect(AGENT_DOMAINS.party).toEqual({ label: 'Party', port: 8094 })
    expect(AGENT_DOMAINS.product).toEqual({ label: 'Product', port: 8095 })
    expect(AGENT_DOMAINS.marketing).toEqual({ label: 'Marketing', port: 8096 })
    expect(AGENT_DOMAINS.humanres).toEqual({ label: 'Human Resources', port: 8097 })
    expect(AGENT_DOMAINS.content).toEqual({ label: 'Content', port: 8098 })
    expect(AGENT_DOMAINS.security).toEqual({ label: 'Security', port: 8099 })
    expect(AGENT_DOMAINS.workeffort).toEqual({ label: 'Work Effort', port: 8101 })
    expect(AGENT_DOMAINS.other).toEqual({ label: 'Other', port: 8100 })
  })

  it('rewrites all three endpoints when the domain changes', () => {
    expect(urlsForDomain('orders')).toEqual({
      apiUrl: 'http://localhost:8089/chat',
      ofbizAuthUrl: 'http://localhost:8089/auth',
      refreshUrl: 'http://localhost:8089/refresh',
    })
    expect(urlsForDomain('accounting')).toEqual({
      apiUrl: 'http://localhost:8091/chat',
      ofbizAuthUrl: 'http://localhost:8091/auth',
      refreshUrl: 'http://localhost:8091/refresh',
    })
    expect(urlsForDomain('party')).toEqual({
      apiUrl: 'http://localhost:8094/chat',
      ofbizAuthUrl: 'http://localhost:8094/auth',
      refreshUrl: 'http://localhost:8094/refresh',
    })
    expect(urlsForDomain('product')).toEqual({
      apiUrl: 'http://localhost:8095/chat',
      ofbizAuthUrl: 'http://localhost:8095/auth',
      refreshUrl: 'http://localhost:8095/refresh',
    })
    expect(urlsForDomain('marketing')).toEqual({
      apiUrl: 'http://localhost:8096/chat',
      ofbizAuthUrl: 'http://localhost:8096/auth',
      refreshUrl: 'http://localhost:8096/refresh',
    })
    expect(urlsForDomain('humanres')).toEqual({
      apiUrl: 'http://localhost:8097/chat',
      ofbizAuthUrl: 'http://localhost:8097/auth',
      refreshUrl: 'http://localhost:8097/refresh',
    })
    expect(urlsForDomain('content')).toEqual({
      apiUrl: 'http://localhost:8098/chat',
      ofbizAuthUrl: 'http://localhost:8098/auth',
      refreshUrl: 'http://localhost:8098/refresh',
    })
    expect(urlsForDomain('security')).toEqual({
      apiUrl: 'http://localhost:8099/chat',
      ofbizAuthUrl: 'http://localhost:8099/auth',
      refreshUrl: 'http://localhost:8099/refresh',
    })
    expect(urlsForDomain('workeffort')).toEqual({
      apiUrl: 'http://localhost:8101/chat',
      ofbizAuthUrl: 'http://localhost:8101/auth',
      refreshUrl: 'http://localhost:8101/refresh',
    })
    expect(urlsForDomain('other')).toEqual({
      apiUrl: 'http://localhost:8100/chat',
      ofbizAuthUrl: 'http://localhost:8100/auth',
      refreshUrl: 'http://localhost:8100/refresh',
    })
  })

  it('falls back to the O2C domain for unknown values', () => {
    expect(isAgentDomain('accounting')).toBe(true)
    expect(isAgentDomain('humanres')).toBe(true)
    expect(isAgentDomain('security')).toBe(true)
    expect(isAgentDomain('workeffort')).toBe(true)
    expect(isAgentDomain('other')).toBe(true)
    expect(isAgentDomain('unknown')).toBe(false)
    expect(domainMeta('unknown')).toBe(AGENT_DOMAINS.orders)
  })

  it('swaps the quick prompts per domain', () => {
    expect(quickPromptsFor('orders')).toBe(O2C_QUICK_PROMPTS)
    expect(quickPromptsFor('accounting')).toBe(ACCOUNTING_QUICK_PROMPTS)
    expect(quickPromptsFor('unknown')).toBe(O2C_QUICK_PROMPTS)
    expect(QUICK_PROMPTS_BY_DOMAIN.accounting.map((p) => p.label)).toEqual([
      'Invoice Status',
      'Apply Payment',
      'GL Balance',
      'Close Period',
    ])
    expect(QUICK_PROMPTS_BY_DOMAIN.shipment.map((p) => p.label)).toEqual([
      'Create Shipment',
      'Create Package',
      'Confirm Delivery',
      'Close Shipment',
      'Archive Shipment',
    ])
    expect(QUICK_PROMPTS_BY_DOMAIN.facility_inventory.map((p) => p.label)).toEqual([
      'Create Facility',
      'Transfer Stock',
      'Physical Inventory',
      'Close Facility Audit',
    ])
    expect(QUICK_PROMPTS_BY_DOMAIN.party.map((p) => p.label)).toEqual([
      'Create Party',
      'Add Contact',
      'Onboard Vendor',
      'Deactivate Party',
    ])
    expect(QUICK_PROMPTS_BY_DOMAIN.product.map((p) => p.label)).toEqual([
      'Create Product',
      'Set Price',
      'Map Supplier',
      'Discontinue Product',
    ])
    expect(QUICK_PROMPTS_BY_DOMAIN.marketing.map((p) => p.label)).toEqual([
      'Create Campaign',
      'Build Contact List',
      'New Opportunity',
      'Close Campaign',
    ])
    expect(QUICK_PROMPTS_BY_DOMAIN.humanres.map((p) => p.label)).toEqual([
      'Create Employment',
      'Performance Review',
      'Request Leave',
      'Terminate Employment',
    ])
    expect(QUICK_PROMPTS_BY_DOMAIN.content.map((p) => p.label)).toEqual([
      'Create Content',
      'Create Web Page',
      'Create Survey',
      'Archive Content',
    ])
    expect(QUICK_PROMPTS_BY_DOMAIN.security.map((p) => p.label)).toEqual([
      'Create User Login',
      'Assign Security Group',
      'Audit Login History',
      'Deactivate Login',
    ])
    expect(QUICK_PROMPTS_BY_DOMAIN.workeffort.map((p) => p.label)).toEqual([
      'Create Work Effort',
      'Assign Work Effort',
      'Log Time',
      'Close Work Effort',
    ])
    expect(QUICK_PROMPTS_BY_DOMAIN.other.map((p) => p.label)).toEqual([
      'Create UOM',
      'Add Note',
      'Look Up Records',
      'Archive Record',
    ])
    for (const item of ACCOUNTING_QUICK_PROMPTS) {
      expect(typeof item.icon).not.toBe('undefined')
      expect(item.prompt.length).toBeGreaterThan(10)
    }
  })
})

describe('MOCK_BOT_RESPONSES', () => {
  it('covers every mock route and keeps tool traces structured', () => {
    expect(Object.keys(MOCK_BOT_RESPONSES)).toEqual([
      'inventory',
      'order',
      'invoice',
      'generic',
    ])

    for (const [key, reply] of Object.entries(MOCK_BOT_RESPONSES)) {
      expect(typeof reply.text, key).toBe('string')
      expect(reply.text.length, key).toBeGreaterThan(0)
      expect(Array.isArray(reply.toolsUsed), key).toBe(true)
      for (const call of reply.toolsUsed) {
        expect(call.tool).toMatch(/^ofbiz_order_o2c\./)
        expect(call).toHaveProperty('input')
        expect(call).toHaveProperty('output')
        expect(call.durationMs).toBeGreaterThan(0)
      }
    }
  })

  it('returns the O2C order identifiers the UI promises', () => {
    expect(MOCK_BOT_RESPONSES.order.text).toContain('SO-50021')
    expect(MOCK_BOT_RESPONSES.invoice.text).toContain('INV-2024-8849')
    expect(MOCK_BOT_RESPONSES.inventory.text).toContain('SKU-9988')
  })

  it('has no tool traces for the generic fallback', () => {
    expect(MOCK_BOT_RESPONSES.generic.toolsUsed).toEqual([])
  })
})

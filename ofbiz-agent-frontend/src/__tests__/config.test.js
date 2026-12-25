import { describe, expect, it } from 'vitest'
import { AGENT_DOMAINS, QUICK_PROMPTS_BY_DOMAIN } from '../ofbiz_agent_chat.tsx'

describe('AGENT_DOMAINS', () => {
  it('maps every UI domain to the port declared by its server.py', () => {
    expect(AGENT_DOMAINS).toEqual({
      orders: { label: 'Orders', port: 8089 },
      accounting: { label: 'Accounting', port: 8091 },
      shipment: { label: 'Shipment', port: 8092 },
      facility_inventory: { label: 'Facility & Inventory', port: 8093 },
      party: { label: 'Party', port: 8094 },
      product: { label: 'Product', port: 8095 },
      marketing: { label: 'Marketing', port: 8096 },
      humanres: { label: 'Human Resources', port: 8097 },
      content: { label: 'Content', port: 8098 },
      security: { label: 'Security', port: 8099 },
      workeffort: { label: 'Work Effort', port: 8101 },
      other: { label: 'Other', port: 8100 },
    })
  })
})

describe('QUICK_PROMPTS_BY_DOMAIN', () => {
  it('defines prompts for every agent domain', () => {
    expect(Object.keys(QUICK_PROMPTS_BY_DOMAIN).sort()).toEqual(
      Object.keys(AGENT_DOMAINS).sort(),
    )
  })

  it('gives every prompt a label, non-empty prompt, and icon', () => {
    for (const [domain, prompts] of Object.entries(QUICK_PROMPTS_BY_DOMAIN)) {
      expect(prompts.length, domain).toBeGreaterThan(0)
      for (const item of prompts) {
        expect(typeof item.label, domain).toBe('string')
        expect(item.label.length, domain).toBeGreaterThan(0)
        expect(typeof item.icon, domain).toBe('string')
        expect(item.prompt.length, domain).toBeGreaterThan(10)
      }
    }
  })

  it('exposes the expected shortcuts for each domain', () => {
    const expected = {
      orders: ['Check Inventory', 'Create Sales Order', 'Invoice Status', 'Customer Credit'],
      accounting: ['Invoice Status', 'Apply Payment', 'GL Balance', 'Close Period'],
      shipment: ['Create Shipment', 'Create Package', 'Confirm Delivery', 'Close Shipment', 'Archive Shipment'],
      facility_inventory: ['Create Facility', 'Transfer Stock', 'Physical Inventory', 'Close Facility Audit'],
      party: ['Create Party', 'Add Contact', 'Onboard Vendor', 'Deactivate Party'],
      product: ['Create Product', 'Set Price', 'Map Supplier', 'Discontinue Product'],
      marketing: ['Create Campaign', 'Build Contact List', 'New Opportunity', 'Close Campaign'],
      humanres: ['Create Employment', 'Performance Review', 'Request Leave', 'Terminate Employment'],
      content: ['Create Content', 'Create Web Page', 'Create Survey', 'Archive Content'],
      security: ['Create User Login', 'Assign Security Group', 'Audit Login History', 'Deactivate Login'],
      workeffort: ['Create Work Effort', 'Assign Work Effort', 'Log Time', 'Close Work Effort'],
      other: ['Create UOM', 'Add Note', 'Look Up Records', 'Archive Record'],
    }
    for (const [domain, labels] of Object.entries(expected)) {
      expect(QUICK_PROMPTS_BY_DOMAIN[domain].map((p) => p.label), domain).toEqual(labels)
    }
  })
})

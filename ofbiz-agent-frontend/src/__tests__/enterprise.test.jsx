import { render, screen, waitFor } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest';
import ChatApp from '../ofbiz_agent_chat.tsx';
import {
  ROLES,
  extractDocumentText,
  formatTranscript,
  renderTemplate,
  templateFields,
  templateFormSpec,
} from '../enterprise.js';
import { authPayload, chatInput, composerSendButton, jsonResponse } from './helpers.jsx';

describe('enterprise helper functions', () => {
  it('renders parameterized templates and builds a form spec', () => {
    const query = 'Show shipment for order {{orderId}} due {{dueDate}}';
    expect(templateFields(query).map((f) => f.name)).toEqual(['orderId', 'dueDate']);
    expect(renderTemplate(query, { orderId: 'DEMO10090', dueDate: '2026-01-10' }))
      .toBe('Show shipment for order DEMO10090 due 2026-01-10');
    const spec = templateFormSpec({ name: 'Shipment lookup', query });
    expect(spec.title).toBe('Run Template: Shipment lookup');
    expect(spec.submitMessage({ orderId: 'DEMO10090', dueDate: '2026-01-10' }))
      .toBe('Show shipment for order DEMO10090 due 2026-01-10');
    expect(templateFormSpec({ name: 'Plain', query: 'list invoices' })).toBeNull();
    expect(ROLES.map((r) => r.value)).toContain('viewer');
  });

  it('formats conversation transcripts with citations', () => {
    const md = formatTranscript(
      [
        { role: 'user', text: 'Where is my shipment?' },
        { role: 'assistant', text: 'Shipment 9998', auditId: 'req1' },
      ],
      [{ request_id: 'req1', role: 'admin', domain: 'shipment', timestamp: '2026-01-01T00:00:00Z', services: ['performFindList'], entities: ['shipments'], evidence: ['shipmentId=9998'] }],
    );
    expect(md).toContain('Shipment 9998');
    expect(md).toContain('OFBiz services: performFindList');
    expect(md).toContain('Evidence: shipmentId=9998');
  });

  it('extracts document fields from plain text files', async () => {
    const meta = await extractDocumentText({ name: 'po.txt', type: 'text/plain', size: 40, text: 'Order ID: DEMO10090' });
    expect(meta.text).toBe('Order ID: DEMO10090');
  });
});

describe('enterprise assistant capabilities in chat UI', () => {
  beforeEach(() => {
    vi.stubGlobal('fetch', vi.fn());
  });

  afterEach(() => {
    vi.unstubAllGlobals();
  });

  async function loginLive(user) {
    await user.click(screen.getByRole('button', { name: /start authendicated/i }));
    await screen.findByText(/assistant api: http:\/\/localhost:8087\/chat/i);
  }

  it('gates a destructive action behind an explicit confirmation preview', async () => {
    const spec = {
      confirmation_id: 'confirm_abc123', title: 'Confirm Destructive Action', risk: 'high',
      domain: 'orders', action: 'cancel', summary: 'Review before executing.',
      original_query: 'Cancel order DEMO10090', fields: ['DEMO10090'],
      confirmLabel: 'Confirm & execute', cancelLabel: 'Discard',
    };
    const audit = { request_id: 'req_c1', timestamp: '2026-01-01T00:00:00Z', role: 'admin', domain: 'orders', routed_to: 'pending_confirmation', services: [], entities: [], evidence: ['DEMO10090'], latency_ms: 12 };
    fetch
      .mockResolvedValueOnce(jsonResponse(authPayload))
      .mockResolvedValueOnce(jsonResponse({
        reply: 'Before executing this in OFBiz, please review and confirm the orders operation.',
        confirmation: spec, audit,
      }))
      .mockResolvedValueOnce(jsonResponse({
        reply: 'Order DEMO10090 cancelled.',
        confirmation: { status: 'executed', confirmation_id: 'confirm_abc123' },
        audit: { ...audit, request_id: 'req_c2', routed_to: 'http://orders:8089/chat', services: ['cancelOrder'] },
      }));
    const user = userEvent.setup();
    render(<ChatApp />);
    await loginLive(user);

    await user.type(chatInput(), 'Cancel order DEMO10090');
    await user.click(composerSendButton());
    expect(await screen.findByText('Review before executing.')).toBeInTheDocument();
    expect(screen.getByText('DESTRUCTIVE ACTION')).toBeInTheDocument();
    expect(screen.getByText(/audit trail & citations/i)).toBeInTheDocument();

    await user.click(screen.getByRole('button', { name: /confirm & execute/i }));
    await waitFor(() => expect(fetch).toHaveBeenCalledTimes(3));
    const resume = JSON.parse(fetch.mock.calls[2][1].body);
    expect(resume.action_id).toBe('confirm_abc123');
    expect(resume.user_decision).toBe('confirm');
    expect(await screen.findByText('Order DEMO10090 cancelled.')).toBeInTheDocument();
  });

  it('sends role and write-confirmation settings and loads alerts through assistant-only /chat', async () => {
    const alerts = [{ id: 'shipment:9998', category: 'shipment', severity: 'warning', title: 'Shipment 9998 is SHIPMENT_INPUT', detail: 'Order DEMO10090', recommended_action: 'Check status.' }];
    fetch
      .mockResolvedValueOnce(jsonResponse(authPayload))
      .mockResolvedValueOnce(jsonResponse({ reply: 'Proactive OFBiz alert digest (1 items):', alerts }))
      .mockResolvedValueOnce(jsonResponse({ reply: 'Sales orders retrieved.', structured_data: { title: 'Sales Orders', subject: 'salesOrders', columns: ['orderId'], rows: [{ orderId: 'DEMO10090' }], count: 1 } }));
    const user = userEvent.setup();
    render(<ChatApp />);
    await loginLive(user);

    await user.selectOptions(screen.getByLabelText(/assistant role/i), 'viewer');
    await user.click(screen.getByLabelText(/require confirmation for writes/i));
    await user.click(screen.getByRole('button', { name: /enterprise hub/i }));
    expect(await screen.findByText('Shipment 9998 is SHIPMENT_INPUT')).toBeInTheDocument();
    const alertBody = JSON.parse(fetch.mock.calls[1][1].body);
    expect(alertBody.command).toBe('alerts');
    expect(alertBody.role).toBe('viewer');
    expect(fetch.mock.calls[1][1].headers.ofbizrole).toBe('viewer');

    await user.click(screen.getByRole('button', { name: /^close$/i }));
    await user.type(chatInput(), 'list sales orders');
    await user.click(composerSendButton());
    const chatBody = JSON.parse(fetch.mock.calls[2][1].body);
    expect(chatBody.role).toBe('viewer');
    expect(chatBody.require_confirmation).toBe(true);
  });

  it('supports saved templates, feedback, and ticket queue operations via /chat', async () => {
    fetch
      .mockResolvedValueOnce(jsonResponse(authPayload))
      .mockResolvedValueOnce(jsonResponse({ reply: 'Ticket queue loaded.', tickets: [{ ticket_id: 'OFC-1234', status: 'open', domain: 'shipment', priority: 'urgent', summary: 'Delay escalation', created_at: '2026-01-01T00:00:00Z' }] }))
      .mockResolvedValueOnce(jsonResponse({ reply: 'Ticket OFC-1234 is now in_progress.' }))
      .mockResolvedValueOnce(jsonResponse({ reply: 'Ticket queue loaded.', tickets: [{ ticket_id: 'OFC-1234', status: 'in_progress', domain: 'shipment', priority: 'urgent', summary: 'Delay escalation', created_at: '2026-01-01T00:00:00Z' }] }))
      .mockResolvedValueOnce(jsonResponse({ reply: 'Thank you — your feedback was recorded for quality review.' }));
    const user = userEvent.setup();
    render(<ChatApp />);
    await loginLive(user);

    await user.click(screen.getByRole('button', { name: /^tickets$/i }));
    expect(await screen.findByText('OFC-1234')).toBeInTheDocument();
    await user.click(screen.getByRole('button', { name: /take over/i }));
    await waitFor(() => expect(JSON.parse(fetch.mock.calls[2][1].body).command).toBe('ticket_update'));
    await user.click(screen.getByRole('button', { name: /^close$/i }));

    await user.click(screen.getAllByRole('button', { name: /^yes$/i }).at(-1));
    await waitFor(() => expect(JSON.parse(fetch.mock.calls[4][1].body).command).toBe('feedback'));
  });

  it('saves a parameterized template and opens a form for its placeholders', async () => {
    localStorage.clear();
    fetch.mockResolvedValueOnce(jsonResponse(authPayload));
    const user = userEvent.setup();
    render(<ChatApp />);
    await loginLive(user);

    await user.type(chatInput(), 'Show shipment for order ');
    await user.paste('{{orderId}}');
    await user.click(composerSendButton());
    await user.click(screen.getByRole('button', { name: /save as template/i }));
    expect(screen.getByText(/saved template/i)).toBeInTheDocument();

    await user.click(screen.getByRole('button', { name: /templates \(1\)/i }));
    expect((await screen.findAllByText('Show shipment for order {{orderId}}')).length).toBeGreaterThan(0);
    await user.click(screen.getByRole('button', { name: /^run$/i }));
    expect(await screen.findByRole('dialog', { name: 'Run Template: Show shipment for order {{orderId}}' })).toBeInTheDocument();
    expect(screen.getByLabelText(/order id/i)).toBeInTheDocument();
  });
});

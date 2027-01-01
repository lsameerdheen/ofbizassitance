import { render, screen, waitFor, within } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest';
import ChatApp from '../ofbiz_agent_chat.tsx';
import { authPayload, chatInput, composerSendButton, jsonResponse, loginWithMock } from './helpers.jsx';

class MockRecognizer {
  constructor() {
    this.started = false;
    MockRecognizer.instances.push(this);
  }

  start() { this.started = true; }
  stop() { this.stopped = true; this.onend?.(); }
  emitFinal(transcript) {
    this.onresult?.({
      resultIndex: 0,
      results: [{ 0: { transcript }, isFinal: true }],
    });
  }
}
MockRecognizer.instances = [];

class MockUtterance {
  constructor(text) {
    this.text = text;
    MockUtterance.instances.push(this);
  }
}
MockUtterance.instances = [];

const synthesis = {
  speak: vi.fn((utterance) => MockUtterance.spoken.push(utterance.text)),
  cancel: vi.fn(),
};
MockUtterance.spoken = [];

async function loginLive(user) {
  await user.click(screen.getByRole('button', { name: /start authendicated/i }));
  await screen.findByText(/assistant api: http:\/\/localhost:8087\/chat/i);
}

describe('voice, structured data, and attribute form capabilities', () => {
  beforeEach(() => {
    vi.stubGlobal('fetch', vi.fn());
    MockRecognizer.instances = [];
    MockUtterance.instances = [];
    MockUtterance.spoken = [];
    synthesis.speak.mockClear();
    synthesis.cancel.mockClear();
    window.SpeechRecognition = MockRecognizer;
    window.speechSynthesis = synthesis;
    window.SpeechSynthesisUtterance = MockUtterance;
  });

  afterEach(() => {
    vi.unstubAllGlobals();
    delete window.SpeechRecognition;
    delete window.speechSynthesis;
    delete window.SpeechSynthesisUtterance;
  });

  it('turns dictated speech into a chat query and reads automatically without consent', async () => {
    const user = await loginWithMock();
    await user.click(screen.getByRole('button', { name: /speak query/i }));
    expect(MockRecognizer.instances.at(-1).started).toBe(true);
    MockRecognizer.instances.at(-1).emitFinal('check inventory');

    expect(await screen.findByText('check inventory')).toBeInTheDocument();
    expect(
      await screen.findByText(/450 units available/i, {}, { timeout: 4000 }),
    ).toBeInTheDocument();
    expect(MockUtterance.spoken.at(-1)).toMatch(/450 units available/i);
    expect(screen.queryByText(/may i read the response aloud/i)).not.toBeInTheDocument();
  });

  it('keeps silent when the governance read-aloud option is Silent', async () => {
    const user = await loginWithMock();
    await user.selectOptions(screen.getByLabelText(/read aloud preference/i), 'off');
    await user.type(chatInput(), 'check inventory');
    await user.click(composerSendButton());
    expect(await screen.findByText(/450 units available/i, {}, { timeout: 4000 })).toBeInTheDocument();
    expect(synthesis.speak).not.toHaveBeenCalled();
    expect(screen.queryByText(/may i read the response aloud/i)).not.toBeInTheDocument();
  });

  it('mutes the speaker, cancels speech, and suppresses read-aloud prompts', async () => {
    const user = await loginWithMock();
    await user.click(screen.getByRole('button', { name: /mute speaker/i }));
    expect(synthesis.cancel).toHaveBeenCalled();
    expect(screen.getByText(/speaker muted/i)).toBeInTheDocument();

    await user.type(chatInput(), 'check stock');
    await user.click(composerSendButton());
    expect(await screen.findByText(/450 units available/i, {}, { timeout: 4000 })).toBeInTheDocument();

    expect(synthesis.speak).not.toHaveBeenCalled();
    expect(screen.queryByText(/may i read the response aloud/i)).not.toBeInTheDocument();
    expect(screen.getByRole('button', { name: /unmute speaker/i })).toBeInTheDocument();
  });

  it('opens a subject-titled structured data popup with filters and pagination', async () => {
    const rows = Array.from({ length: 12 }, (_, i) => ({
      orderId: `WSCO${String(10000 + i)}`, statusId: i % 2 ? 'ORDER_APPROVED' : 'ORDER_COMPLETED',
    }));
    fetch
      .mockResolvedValueOnce(jsonResponse(authPayload))
      .mockResolvedValueOnce(jsonResponse({
        reply: 'Sales orders retrieved.',
        structured_data: {
          title: 'Sales Orders', subject: 'salesOrders', columns: ['orderId', 'statusId'], rows, count: rows.length,
        },
      }));
    const user = userEvent.setup();
    render(<ChatApp />);
    await loginLive(user);

    await user.click(screen.getByRole('button', { name: /^create order$/i }));

    const dialog = await screen.findByRole('dialog', { name: 'Sales Orders' });
    expect(dialog).toBeInTheDocument();
    expect(screen.getByRole('heading', { name: 'Sales Orders' })).toBeInTheDocument();
    expect(screen.getByText(/showing 1-10 of 12 records/i)).toBeInTheDocument();

    await user.selectOptions(screen.getByLabelText(/rows per page/i), '5');
    expect(screen.getByText(/showing 1-5 of 12 records/i)).toBeInTheDocument();
    await user.click(screen.getByRole('button', { name: /next/i }));
    expect(screen.getByText(/page 2 of 3/i)).toBeInTheDocument();

    await user.type(screen.getByLabelText(/filter records/i), 'WSCO10000');
    expect(screen.getByText(/showing 1-1 of 1 records/i)).toBeInTheDocument();
    expect(screen.getByText('WSCO10000')).toBeInTheDocument();

    await user.click(screen.getByRole('button', { name: /^close$/i }));
    expect(screen.queryByRole('dialog', { name: 'Sales Orders' })).not.toBeInTheDocument();
  });

  it('shows structured records only in the popup, never as a chat message', async () => {
    fetch
      .mockResolvedValueOnce(jsonResponse(authPayload))
      .mockResolvedValueOnce(jsonResponse({
        reply: 'OFBiz demo Invoice records (2 shown): - partyIdFrom=Company, invoiceTypeId=SALES_INVOICE - partyIdFrom=Acme, invoiceTypeId=PURCHASE_INVOICE',
        structured_data: {
          title: 'Invoices', subject: 'invoices', columns: ['partyIdFrom', 'invoiceTypeId'],
          rows: [{ partyIdFrom: 'Company', invoiceTypeId: 'SALES_INVOICE' }, { partyIdFrom: 'Acme', invoiceTypeId: 'PURCHASE_INVOICE' }],
          count: 2,
        },
      }));
    const user = userEvent.setup();
    render(<ChatApp />);
    await loginLive(user);

    await user.type(chatInput(), 'list sales invoices');
    await user.click(composerSendButton());

    const dialog = await screen.findByRole('dialog', { name: 'Invoices' });
    expect(within(dialog).getAllByText('SALES_INVOICE').length).toBeGreaterThan(0);
    const chatBubbles = document.querySelectorAll('div.whitespace-pre-wrap.text-sm');
    const chatText = Array.from(chatBubbles).map((d) => d.textContent).join(' ');
    expect(chatText).not.toContain('partyIdFrom');
    expect(chatText).not.toContain('SALES_INVOICE');
    expect(chatText).toMatch(/I found 2 records for Invoices/i);
  });

  it('shows an attribute form popup and feeds submitted values back as a done answer', async () => {
    const spec = {
      title: 'Create Reference Data - Unit of Measure',
      fields: [
        { name: 'uomId', label: 'Unit of Measure ID (uomId)', required: true },
        { name: 'description', label: 'Description', required: false },
      ],
      submitLabel: 'Submit and say done',
      messagePrefix: 'Done. Here are the requested values:',
    };
    fetch
      .mockResolvedValueOnce(jsonResponse(authPayload))
      .mockResolvedValueOnce(jsonResponse({ reply: 'I need the unit-of-measure ID (uomId).', form_spec: spec }))
      .mockResolvedValueOnce(jsonResponse({ reply: 'Reference data created.' }));
    const user = userEvent.setup();
    render(<ChatApp />);
    await loginLive(user);

    await user.type(chatInput(), 'create a unit of measure');
    await user.click(composerSendButton());

    expect(await screen.findByRole('dialog', { name: spec.title })).toBeInTheDocument();
    await user.type(screen.getByLabelText(/unit of measure id/i), 'BOX');
    await user.type(screen.getByLabelText(/description/i), 'Shipping carton');
    await user.click(screen.getByRole('button', { name: /submit and say done/i }));

    await waitFor(() => expect(fetch).toHaveBeenCalledTimes(3));
    const secondChatBody = JSON.parse(fetch.mock.calls[2][1].body);
    expect(secondChatBody.message).toMatch(/^Done\./);
    expect(secondChatBody.message).toContain('Unit of Measure ID (uomId)=BOX');
    expect(secondChatBody.message).toContain('Description=Shipping carton');
    expect(await screen.findByText('Reference data created.')).toBeInTheDocument();
  });

  it('sends the default query when a quick operation chat button is clicked', async () => {
    fetch
      .mockResolvedValueOnce(jsonResponse(authPayload))
      .mockResolvedValueOnce(jsonResponse({ reply: 'DemoCatalog retrieved.' }));
    const user = userEvent.setup();
    render(<ChatApp />);
    await loginLive(user);

    await user.click(screen.getByRole('button', { name: /^product catalog$/i }));
    await screen.findByText('DemoCatalog retrieved.');
    expect(JSON.parse(fetch.mock.calls[1][1].body).message).toBe('list the product catalog for create order');
  });
});

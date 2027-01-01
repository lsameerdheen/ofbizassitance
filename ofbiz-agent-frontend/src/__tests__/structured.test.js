import { describe, expect, it } from 'vitest';
import {
  extractFormSpec,
  extractStructuredData,
  filterRows,
  paginateRows,
  toCsv,
} from '../structured.js';

describe('structured data extraction', () => {
  it('detects nested domain salesOrders and builds a subject-specific headline', () => {
    const data = {
      reply: 'Created a new OFBiz sales order',
      result: {
        routed_to: 'http://orders:8089/chat',
        result: {
          salesOrders: [
            { orderId: 'DEMO10090', statusId: 'ORDER_APPROVED', grandTotal: 50.85 },
            { orderId: 'WSCO10000', statusId: 'ORDER_APPROVED', grandTotal: 0.0 },
          ],
        },
      },
    };
    const table = extractStructuredData(data);
    expect(table.title).toBe('Sales Orders');
    expect(table.subject).toBe('salesOrders');
    expect(table.columns).toEqual(['orderId', 'statusId', 'grandTotal']);
    expect(table.rows).toHaveLength(2);
  });

  it('honors assistant-provided structured_data and derives entity titles for generic rows', () => {
    const provided = {
      title: 'Invoices', subject: 'rows', columns: ['invoiceId'], rows: [{ invoiceId: 'demo10000' }], count: 1,
    };
    expect(extractStructuredData({ structured_data: provided })).toEqual(provided);
    const generic = extractStructuredData({ result: { entity: 'Invoice', rows: [{ invoiceId: 'demo10000' }] } });
    expect(generic.title).toBe('Invoices');
  });

  it('filters and paginates rows', () => {
    const rows = [
      { id: '1', status: 'OPEN' },
      { id: '2', status: 'APPROVED' },
      { id: '3', status: 'OPEN' },
    ];
    const filtered = filterRows(rows, 'open', { status: 'OPEN' });
    expect(filtered).toHaveLength(2);
    const page = paginateRows(filtered, 1, 1);
    expect(page.totalPages).toBe(2);
    expect(page.rows).toEqual([{ id: '1', status: 'OPEN' }]);
    expect(page.start).toBe(1);
    expect(page.end).toBe(1);
    expect(toCsv({ columns: ['id', 'status'] }, filtered)).toContain('"1","OPEN"');
  });
});

describe('attribute form extraction', () => {
  it('uses assistant-provided form_spec', () => {
    const spec = { title: 'Unit of Measure', fields: [{ name: 'uomId', label: 'Unit of Measure ID' }] };
    expect(extractFormSpec({ form_spec: spec })).toEqual(spec);
  });

  it('builds a form from decision.missing_fields', () => {
    const spec = extractFormSpec(
      { decision: { missing_fields: ['What is the order ID?'], domain: 'orders' } },
      'Please provide the order id.',
    );
    expect(spec.fields[0].name).toBe('orderId');
    expect(spec.submitLabel).toBe('Submit and say done');
  });

  it('builds a select field for shipment-area clarifications and ignores successful replies', () => {
    const clarification = extractFormSpec(
      {},
      'Please provide which shipment area this is about (outbound/picking, packing/carrier, delivery/receipt).',
    );
    expect(clarification.title).toBe('Clarify Shipment Area');
    expect(clarification.fields[0].options).toContain('outbound/picking');
    expect(extractFormSpec({}, 'Order DEMO10090 status=ORDER_APPROVED, shipment=9998.')).toBeNull();
  });
});

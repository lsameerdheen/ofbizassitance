// Pure helpers that turn assistant /chat payloads into a structured data table
// specification (filters + pagination) and a structured attribute form spec.

const DATASET_KEYS = [
  'salesOrders', 'orderList', 'products', 'categories', 'orderItems',
  'invoices', 'shipments', 'reservations', 'parties', 'rows', 'list',
  'inventoryItems', 'purchaseOrders', 'workEfforts',
];

const TITLE_BY_KEY = {
  salesOrders: 'Sales Orders',
  orderList: 'Sales Orders',
  products: 'Product Catalog - Products',
  categories: 'Product Categories',
  orderItems: 'Order Items',
  invoices: 'Invoices',
  shipments: 'Shipments',
  reservations: 'Inventory Reservations',
  parties: 'Parties / Customers',
  inventoryItems: 'Inventory Stock',
  purchaseOrders: 'Purchase Orders',
  workEfforts: 'Work Efforts',
};

const ENTITY_TITLES = {
  invoice: 'Invoices',
  sales_invoice: 'Sales Invoices',
  shipment: 'Shipments',
  order: 'Orders',
  product: 'Products',
  inventoryitem: 'Inventory Stock',
  party: 'Parties / Customers',
  orderitem: 'Order Items',
  workeffort: 'Work Efforts',
};

const IGNORED_STAMPS = ['createdStamp', 'createdTxStamp', 'lastUpdatedStamp', 'lastUpdatedTxStamp'];

function scalarCell(value) {
  if (value === null || value === undefined || ['string', 'number', 'boolean'].includes(typeof value)) {
    return value ?? '';
  }
  try {
    return JSON.stringify(value);
  } catch {
    return String(value);
  }
}

function cleanRow(row) {
  if (!row || typeof row !== 'object' || Array.isArray(row)) return null;
  const out = {};
  Object.entries(row).forEach(([k, v]) => {
    if (!IGNORED_STAMPS.includes(k)) out[k] = scalarCell(v);
  });
  return Object.keys(out).length ? out : null;
}

function candidateContainers(data) {
  const containers = [];
  const push = (obj) => {
    if (obj && typeof obj === 'object' && !containers.includes(obj)) containers.push(obj);
  };
  push(data);
  push(data?.result);
  push(data?.result?.result);
  if (typeof data?.reply === 'string' && data.reply.trim().startsWith('{')) {
    try {
      const nested = JSON.parse(data.reply);
      push(nested);
      push(nested?.result);
      push(nested?.result?.result);
    } catch {
      // Ignore non-JSON reply text.
    }
  }
  return containers;
}

export function extractStructuredData(data) {
  if (!data) return null;
  for (const c of candidateContainers(data)) {
    if (c?.structured_data && Array.isArray(c.structured_data.rows) && c.structured_data.rows.length) {
      return c.structured_data;
    }
  }

  let best = null;
  for (const container of candidateContainers(data)) {
    for (const key of DATASET_KEYS) {
      const raw = container?.[key];
      if (!Array.isArray(raw)) continue;
      const rows = raw.map(cleanRow).filter(Boolean);
      if (!rows.length) continue;
      if (!best || rows.length > best.rows.length) {
        const context = String(container.entity || container.intent || data?.result?.domain || '');
        best = { key, rows, context };
      }
    }
  }
  if (!best) return null;

  const columns = [];
  best.rows.slice(0, 20).forEach((row) => {
    Object.keys(row).forEach((col) => {
      if (!columns.includes(col)) columns.push(col);
    });
  });
  const title =
    TITLE_BY_KEY[best.key] ||
    ENTITY_TITLES[best.context.toLowerCase()] ||
    (best.key === 'rows' ? 'OFBiz Records' : best.key.replace(/_/g, ' ').replace(/\b\w/g, (c) => c.toUpperCase()));

  return {
    title,
    subject: best.key,
    sourceKey: best.key,
    columns,
    rows: best.rows.slice(0, 100),
    count: best.rows.length,
  };
}

const FIELD_LABELS = {
  uomId: 'Unit of Measure ID (uomId)',
  orderId: 'Order ID (orderId)',
  invoiceId: 'Invoice ID (invoiceId)',
  productId: 'Product ID (productId)',
  partyId: 'Party ID (partyId)',
  shipmentId: 'Shipment ID (shipmentId)',
  quantity: 'Quantity',
  shipment_area: 'Shipment Area',
  request_details: 'Additional Details',
};

const DOMAIN_ID_FIELD = {
  orders: 'orderId', shipment: 'orderId', fulfilment: 'orderId',
  purchaseorder: 'orderId', accounting: 'invoiceId', finance: 'invoiceId',
  product: 'productId', party: 'partyId', facility_inventory: 'productId', other: 'uomId',
};

const CLARIFICATION_FORMS = [
  {
    pattern: /which\s+shipment\s+area/i,
    title: 'Clarify Shipment Area',
    fields: [
      { name: 'shipment_area', label: 'Shipment Area', options: ['outbound/picking', 'packing/carrier', 'delivery/receipt'] },
      { name: 'orderId', label: 'Order ID (orderId)' },
    ],
  },
  {
    pattern: /unit[- ]of[- ]measure\s+id|\(uomid\)/i,
    title: 'Create Reference Data - Unit of Measure',
    fields: [
      { name: 'uomId', label: 'Unit of Measure ID (uomId)' },
      { name: 'description', label: 'Description', required: false },
    ],
  },
  {
    pattern: /please\s+provide\s+the\s+relevant\s+id/i,
    title: 'Provide Requested Identifier',
    fields: [
      { name: 'recordId', label: 'Record ID' },
      { name: 'request_details', label: 'What would you like to do?' },
    ],
  },
];

function humanize(name) {
  return String(name || '')
    .replace(/([a-z0-9])([A-Z])/g, '$1 $2')
    .replace(/_/g, ' ')
    .replace(/\b\w/g, (c) => c.toUpperCase())
    .trim();
}

function formField(name, extra = {}) {
  const clean = String(name || '').trim();
  const label = extra.label || FIELD_LABELS[clean] || humanize(clean);
  return {
    name: clean,
    label,
    required: extra.required !== false,
    type: extra.type || (/qty|quantity|amount|price|count/i.test(clean) ? 'number' : 'text'),
    placeholder: extra.placeholder || `Enter ${label}`,
    ...extra,
  };
}

export function extractFormSpec(data, replyText = '') {
  if (!data) return null;
  for (const c of candidateContainers(data)) {
    if (c?.form_spec && Array.isArray(c.form_spec.fields) && c.form_spec.fields.length) {
      return c.form_spec;
    }
  }

  const text = String(replyText || data?.reply || '');
  const fields = [];
  const seen = new Set();
  const add = (field) => {
    const key = String(field.name || '').toLowerCase();
    if (!key || seen.has(key)) return;
    seen.add(key);
    fields.push(field);
  };

  let title = 'Provide Requested Details';
  for (const template of CLARIFICATION_FORMS) {
    if (template.pattern.test(text)) {
      title = template.title;
      template.fields.forEach((f) => add(formField(f.name, f)));
      break;
    }
  }

  const missing = data?.decision?.missing_fields || [];
  (Array.isArray(missing) ? missing : []).forEach((item) => {
    if (!item) return;
    if (typeof item === 'object') {
      add(formField(item.name, item));
      return;
    }
    const phrase = String(item).trim();
    const idMatch = phrase.match(/\b([A-Za-z][A-Za-z0-9_]*id)\b/i) || phrase.match(/\b([A-Za-z]+)\s+id\b/i);
    if (idMatch) {
      const base = idMatch[1].replace(/_?id$/i, '');
      if (base) add(formField(`${base}Id`));
    }
    else if (/^(domain|action_verb)$/i.test(phrase)) add(formField('request_details', { label: 'What would you like to do?' }));
    else add(formField('request_details', { label: phrase.includes('?') ? phrase : humanize(phrase) }));
  });

  if (!fields.length && /\b(need|provide|specify|required|missing)\b/i.test(text)) {
    const tokens = text.match(/\(([A-Za-z][A-Za-z0-9_]{2,})\)/g) || [];
    tokens.forEach((t) => {
      const token = t.slice(1, -1);
      if (/(id|name|code|date|qty|quantity|type)$/i.test(token)) add(formField(token));
    });
    if (!fields.length) {
      const domain = String(data?.result?.domain || data?.decision?.domain || '').toLowerCase();
      if (/\b(id|identifier)\b/i.test(text)) add(formField(DOMAIN_ID_FIELD[domain] || 'recordId'));
      else if (/\b(detail|information|clarif|specify|which)\b/i.test(text)) add(formField('request_details', { label: 'Requested Details' }));
    }
  }

  if (!fields.length) return null;
  return {
    title,
    fields: fields.slice(0, 8),
    submitLabel: 'Submit and say done',
    messagePrefix: 'Done. Here are the requested values:',
  };
}

export function filterRows(rows, search, columnFilters = {}) {
  const term = String(search || '').trim().toLowerCase();
  const active = Object.entries(columnFilters || {}).filter(([, value]) => String(value || '').trim());
  return (rows || []).filter((row) => {
    if (term && !Object.values(row).some((v) => String(v ?? '').toLowerCase().includes(term))) return false;
    return active.every(([col, value]) =>
      String(row[col] ?? '').toLowerCase().includes(String(value).trim().toLowerCase()),
    );
  });
}

export function paginateRows(rows, page, pageSize) {
  const total = rows.length;
  const totalPages = Math.max(1, Math.ceil(total / pageSize));
  const currentPage = Math.min(Math.max(1, page), totalPages);
  const start = (currentPage - 1) * pageSize;
  return {
    rows: rows.slice(start, start + pageSize),
    page: currentPage,
    totalPages,
    start: total ? start + 1 : 0,
    end: Math.min(start + pageSize, total),
    total,
  };
}

export function toCsv(dataset, rows) {
  const cols = dataset?.columns || [];
  const escape = (v) => `"${String(v ?? '').replace(/"/g, '""')}"`;
  return [cols.map(escape).join(','), ...(rows || []).map((r) => cols.map((c) => escape(r[c])).join(','))].join('\n');
}

// Pure helpers for enterprise assistant capabilities (assistant-only traffic).

export const ROLES = [
  { value: 'admin', label: 'Admin (full access)' },
  { value: 'manager', label: 'Manager (full access)' },
  { value: 'operator', label: 'Operator (writes, PII masked)' },
  { value: 'viewer', label: 'Viewer (read only, amounts masked)' },
  { value: 'guest', label: 'Guest (catalog only, amounts masked)' },
];

export const TEMPLATE_STORAGE_KEY = 'ofbiz_saved_templates_v1';

export function loadTemplates() {
  try {
    const raw = window.localStorage?.getItem(TEMPLATE_STORAGE_KEY);
    const parsed = raw ? JSON.parse(raw) : [];
    return Array.isArray(parsed) ? parsed : [];
  } catch {
    return [];
  }
}

export function saveTemplates(templates) {
  try {
    window.localStorage?.setItem(TEMPLATE_STORAGE_KEY, JSON.stringify(templates));
    return true;
  } catch {
    return false;
  }
}

export function templateFields(query) {
  const names = [...new Set(String(query || '').match(/\{\{\s*([A-Za-z][A-Za-z0-9_]*)\s*\}\}/g) || [])];
  return names.map((token) => {
    const name = token.replace(/[{}]/g, '').trim();
    return {
      name,
      label: name.replace(/([a-z0-9])([A-Z])/g, '$1 $2').replace(/_/g, ' ').replace(/\b\w/g, (c) => c.toUpperCase()),
      required: true,
      type: /qty|quantity|amount|price|count/i.test(name) ? 'number' : 'text',
    };
  });
}

export function renderTemplate(query, values) {
  return String(query || '').replace(/\{\{\s*([A-Za-z][A-Za-z0-9_]*)\s*\}\}/g, (_, key) =>
    String(values?.[key] ?? '').trim(),
  );
}

export function templateFormSpec(template) {
  const fields = templateFields(template.query);
  if (!fields.length) return null;
  return {
    title: `Run Template: ${template.name}`,
    fields,
    submitLabel: 'Run query',
    submitMessage: (values) => renderTemplate(template.query, values),
  };
}

export function formatTranscript(messages, auditEntries = []) {
  const lines = ['# OFBiz Assistant Conversation Transcript', `Generated: ${new Date().toISOString()}`, ''];
  messages.forEach((m, idx) => {
    lines.push(`## ${idx + 1}. ${m.role === 'user' ? 'User' : 'Assistant'}`);
    lines.push(String(m.text || ''));
    if (m.route) lines.push(`Route: ${m.route}`);
    const audit = auditEntries.find((a) => a.request_id === m.auditId);
    if (audit) {
      lines.push(`Request ID: ${audit.request_id} | Role: ${audit.role} | Domain: ${audit.domain} | ${audit.timestamp}`);
      if (audit.services?.length) lines.push(`OFBiz services: ${audit.services.join(', ')}`);
      if (audit.entities?.length) lines.push(`Entities: ${audit.entities.join(', ')}`);
      if (audit.evidence?.length) lines.push(`Evidence: ${audit.evidence.join(', ')}`);
    }
    lines.push('');
  });
  return lines.join('\n');
}

export function downloadFile(content, filename, type = 'text/plain;charset=utf-8') {
  const blob = new Blob([content], { type });
  const url = URL.createObjectURL(blob);
  const link = document.createElement('a');
  link.href = url;
  link.download = filename;
  document.body.appendChild(link);
  link.click();
  document.body.removeChild(link);
  URL.revokeObjectURL(url);
}

export function extractDocumentText(file) {
  return new Promise((resolve) => {
    if (!file) return resolve({ name: '', type: '', size: 0, text: '' });
    const name = file.name || 'document';
    const type = file.type || 'application/octet-stream';
    const size = file.size || 0;
    if (!(typeof Blob !== 'undefined' && file instanceof Blob) && typeof file.text === 'string') {
      return resolve({ name, type, size, text: file.text.slice(0, 8000) });
    }
    if (/\.(txt|csv|md|json|xml|log)$/i.test(name) || type.startsWith('text/') || type === 'application/json') {
      const reader = new FileReader();
      reader.onload = () => resolve({ name, type, size, text: String(reader.result || '').slice(0, 8000) });
      reader.onerror = () => resolve({ name, type, size, text: '' });
      reader.readAsText(file);
      return;
    }
    if (/\.pdf$/i.test(name) || type === 'application/pdf') {
      // Lightweight PDF text sniff for uncompressed streams; otherwise metadata only.
      const reader = new FileReader();
      reader.onload = () => {
        const raw = String(reader.result || '');
        const chunks = [...raw.matchAll(/\(([^()]{2,200})\)\s*Tj/g)].map((m) => m[1]);
        resolve({ name, type, size, text: chunks.join(' ').slice(0, 8000) });
      };
      reader.onerror = () => resolve({ name, type, size, text: '' });
      reader.readAsText(file);
      return;
    }
    resolve({ name, type, size, text: '' });
  });
}

// ---------------------------------------------------------------------------
// Role-aware permissions, suggestions, themes and accessibility profiles.
// ---------------------------------------------------------------------------

export const ROLE_PERMISSIONS = {
  admin: { operations: ['read', 'create', 'update', 'approve', 'delete', 'bulk', 'delegate', 'export', 'admin', 'escalate'], maxBulk: 100 },
  manager: { operations: ['read', 'create', 'update', 'approve', 'delete', 'bulk', 'delegate', 'export', 'escalate'], maxBulk: 50 },
  operator: { operations: ['read', 'create', 'update', 'approve', 'export', 'escalate'], maxBulk: 25 },
  viewer: { operations: ['read', 'export', 'escalate'], maxBulk: 0 },
  guest: { operations: ['read', 'escalate'], maxBulk: 0 },
};

export const ACCESSIBILITY_PROFILES = {
  default: { label: 'Default', theme: 'dark', fontScale: 1, highContrast: false, reduceMotion: false, captions: true },
  low_vision: { label: 'Low Vision', theme: 'light', fontScale: 1.3, highContrast: true, reduceMotion: true, captions: true },
  high_contrast: { label: 'High Contrast', theme: 'high-contrast', fontScale: 1.1, highContrast: true, reduceMotion: true, captions: true },
  calm: { label: 'Calm (reduced motion)', theme: 'dark', fontScale: 1, highContrast: false, reduceMotion: true, captions: true },
};

export const PREF_STORAGE_KEY = 'ofbiz_assistant_preferences_v1';

export function loadPreferences() {
  try {
    const raw = window.localStorage?.getItem(PREF_STORAGE_KEY);
    const parsed = raw ? JSON.parse(raw) : {};
    return parsed && typeof parsed === 'object' ? parsed : {};
  } catch {
    return {};
  }
}

export function savePreferences(prefs) {
  try {
    window.localStorage?.setItem(PREF_STORAGE_KEY, JSON.stringify(prefs));
    return true;
  } catch {
    return false;
  }
}

export function roleCan(role, operation) {
  return (ROLE_PERMISSIONS[role]?.operations || ROLE_PERMISSIONS.viewer.operations).includes(operation);
}

export function shouldOpenFormPopup(spec) {
  if (!spec || !Array.isArray(spec.fields) || !spec.fields.length) return false;
  if (spec.mode === 'template' || spec.allowSingleValue === true) return true;
  // Multi-value input forms are used only when more than one attribute is needed.
  return spec.fields.length >= 2;
}

export function buildSuggestions(role, templates = [], partial = '') {
  const rank = { guest: 0, viewer: 1, operator: 2, manager: 3, admin: 4 };
  const level = rank[role] ?? 1;
  const library = [
    { role: 'guest', query: 'list the product catalog for create order' },
    { role: 'viewer', query: 'Check inventory reservations and possible backorders' },
    { role: 'viewer', query: 'Explain the lineage of the sales orders you just returned' },
    { role: 'viewer', query: 'Compare order DEMO10090 vs shipment 9998' },
    { role: 'operator', query: 'Show pending accounts receivable invoices' },
    { role: 'operator', query: 'create a sales order and list back the orders' },
    { role: 'manager', query: 'Approve sales invoice demo10001' },
    { role: 'manager', query: 'Give me an executive KPI digest of open orders, shipments, invoices and low stock' },
    { role: 'admin', query: 'Bulk approve sales invoices DEMO10001, DEMO10002' },
    { role: 'admin', query: 'Delegate ticket OFC-1001 to alice for 8 hours' },
  ].filter((p) => (rank[p.role] ?? 1) <= level).map((p) => p.query);
  const all = [...library, ...templates.map((t) => t.query)];
  const term = String(partial || '').trim().toLowerCase();
  if (!term) return [...new Set(all)].slice(0, 6);
  return [...new Set(all.filter((q) => q.toLowerCase().includes(term)))].slice(0, 6);
}

export function safePlainReply(value) {
  let text = typeof value === 'string' ? value : value == null ? '' : JSON.stringify(value);
  if (text.trim().startsWith('{')) {
    try {
      const parsed = JSON.parse(text);
      if (typeof parsed?.reply === 'string') text = parsed.reply;
      else if (typeof parsed?.user_message === 'string') text = parsed.user_message;
    } catch { /* keep original text */ }
  }
  return text;
}

// Structured record dumps and field=value payloads belong in the Data Explorer
// popup, never as chat bubbles. Plain-English prose (including narrative with
// an occasional inline `status=...` note) is always allowed in chat.
const STRUCTURED_REPLY_PATTERNS = [
  /\brecords?\s*\(\d+\s+shown\)/i,
  /\b\d+\s+(?:OFBiz\s+\w+\s+)?records?\s+shown/i,
  /^\s*[-*]\s+(?:[a-z]+[A-Z][A-Za-z0-9_]*|[A-Za-z][A-Za-z0-9_]*Id)\s*[:=]/m,
  /(?:[a-z]+[A-Z][A-Za-z0-9_]*|[A-Za-z][A-Za-z0-9_]*Id)\s*=\s*[^\s,;]+(?:\s*[,;]\s*[A-Za-z][A-Za-z0-9_]*\s*=)+/,
  /[A-Za-z0-9_-]+\s*=\s*[^;\n]+(?:\s*;\s*[A-Za-z0-9_-]+\s*=\s*[^;\n]+)+/,
  /^\s*[\{\[]\s*["']/m,
];

export function isStructuredReply(value) {
  const text = String(value ?? '').trim();
  if (!text) return false;
  const camelFields = new Set(
    Array.from(text.matchAll(/(?:^|[\s\-•])((?:[a-z]+[A-Z][A-Za-z0-9_]*|[A-Za-z][A-Za-z0-9_]*Id))\s*[=:]/g))
      .map((m) => m[1]),
  );
  const listedRecords = text.match(/^\s*\*\s+[A-Za-z0-9_-]+\s+[-–]\s+/gm) || [];
  if (camelFields.size >= 2 || listedRecords.length >= 2) return true;
  return STRUCTURED_REPLY_PATTERNS.some((p) => p.test(text));
}

export function structuredChatMessage(dataset) {
  if (!dataset) return 'Structured records are shown in the Data Explorer.';
  const count = Number(dataset.count ?? dataset.rows?.length ?? 0);
  const title = dataset.title || 'Records';
  const noun = count === 1 ? 'record' : 'records';
  return `I found ${count} ${noun} for ${title}. The complete records are available in the Structured Results explorer.`;
}


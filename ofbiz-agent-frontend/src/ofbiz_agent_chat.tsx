import React, { useEffect, useMemo, useRef, useState } from 'react';
import { canListen, canSpeak, speak, startRecognition, stopSpeaking } from './voice.js';
import { extractFormSpec, extractStructuredData, toCsv } from './structured.js';
import StructuredDataPopup from './components/StructuredDataPopup.jsx';
import AttributeFormPopup from './components/AttributeFormPopup.jsx';
import ConfirmationCard from './components/ConfirmationCard.jsx';
import EnterprisePanel from './components/EnterprisePanel.jsx';
import SingleValueInline from './components/SingleValueInline.jsx';
import {
  ACCESSIBILITY_PROFILES,
  ROLES,
  ROLE_PERMISSIONS,
  buildSuggestions,
  downloadFile,
  extractDocumentText,
  formatTranscript,
  isStructuredReply,
  loadPreferences,
  loadTemplates,
  roleCan,
  safePlainReply,
  savePreferences,
  saveTemplates,
  shouldOpenFormPopup,
  structuredChatMessage,
  templateFormSpec,
} from './enterprise.js';

// Frequently used OFBiz operations: each chat button carries its default query
// and a role permission used to hide actions the effective role cannot perform.
const QUICK_PROMPTS = [
  { label: 'Shipment Delay', prompt: 'What is the shipment delay status for order #10024? If delayed, should we cancel?', operation: 'read', icon: 'shipment' },
  { label: 'Order & Shipment Analysis', prompt: 'You are an AI assistant integrated with the Apache OFBiz demo project (e.g., the ordermgr or ecommerce module). Your task is to analyze a customer’s order, check the status and estimated delivery date of its associated shipment, and determine whether the order should be cancelled because the shipment is expected to arrive after the confirmed delivery date. where for the response or query from chat reply with order id DEMO10090 whcih is demo sales order id', operation: 'read', icon: 'analysis' },
  { label: 'Expedite Shipment Complaint', prompt: 'I am deeply disappointed with the shipment delay for order DEMO10090. Your system says I can click here to initiate a return, but I am NOT asking for a refund yet. I just want to know if my replacement parts can be expedited, although if that is impossible, I might have to cancel the entire contract entirely. Please advise immediately.', operation: 'read', icon: 'expedite' },
  { label: 'Product Catalog', prompt: 'list the product catalog for create order', operation: 'read', icon: 'catalog' },
  { label: 'Create Order', prompt: 'create a sales order and list back the orders', operation: 'create', icon: 'order' },
  { label: 'Sales Invoices', prompt: 'list sales invoices', operation: 'read', icon: 'invoices' },
  { label: 'Pending AR', prompt: 'Show pending accounts receivable invoices', operation: 'read', icon: 'invoice' },
  { label: 'Inventory Check', prompt: 'Check inventory reservations and possible backorders', operation: 'read', icon: 'inventory' },
  { label: 'Demo Parties', prompt: 'list demo parties', operation: 'read', icon: 'party' },
  { label: 'Purchase Order', prompt: 'Create a purchase order for supplier DemoSupplier', operation: 'create', icon: 'purchase' },
  { label: 'Create Purchase Request', prompt: 'Create a purchase order for supplier DemoSupplier', operation: 'create', icon: 'purchase_request' },
  { label: 'Approve Invoice', prompt: 'Approve sales invoice demo10001', operation: 'approve', icon: 'approve' },
  { label: 'KPI Digest', prompt: 'Give me an executive KPI digest of open orders, shipments, invoices and low stock', operation: 'read', icon: 'kpi' },
];

const RUNTIME_CONFIG = typeof window !== 'undefined' ? (window.__OFBIZ_CONFIG__ || {}) : {};

function assistantBase() {
  // Only the assistant service is browser-facing; it routes to domain services internally.
  return String(RUNTIME_CONFIG.assistantUrl || 'http://localhost:8087').replace(/\/+$/, '');
}

function endpointsFor() {
  const base = assistantBase();
  return { auth: `${base}/auth`, refresh: `${base}/refresh`, chat: `${base}/chat` };
}

function makeSessionId() {
  return `sess_ofbiz_${Math.random().toString(36).slice(2, 10)}`;
}

function mockReplyFor(text) {
  const t = (text || '').toLowerCase();
  if (t.includes('inventory') || t.includes('stock') || t.includes('backorder')) {
    return {
      text: 'Inventory check complete: reservations reviewed. SKU-9988 has 450 units available at WH-MAIN; no backorder required.',
      tools: [{ name: 'assistant.inventory.check', input: { query: text }, output: { sku: 'SKU-9988', available_qty: 450, reserved_qty: 20 } }],
    };
  }
  if (t.includes('invoice') || t.includes('ar') || t.includes('accounts receivable')) {
    return {
      text: 'Pending AR retrieved: Invoice INV-2024-8849 is INVOICE_READY, outstanding amount 1200.00 USD.',
      tools: [{ name: 'assistant.finance.pending_ar', input: { type: 'AR' }, output: { invoiceId: 'INV-2024-8849', statusId: 'INVOICE_READY', total: 1200.0 } }],
    };
  }
  if (t.includes('shipment') || t.includes('delay') || t.includes('dispatch')) {
    return {
      text: 'Order #10024 shipment is delayed (estimated delivery is after the confirmed delivery date). Recommendation: cancellation is possible if the ETA misses the confirmed delivery date; I can also assist with expedited replacement options before cancellation.',
      tools: [{ name: 'assistant.fulfilment.shipment_delay', input: { orderId: '10024' }, output: { orderId: '10024', shipmentStatus: 'SHIPMENT_INPUT', estimatedDeliveryDate: '2026-01-10', recommend_cancel: true } }],
    };
  }
  if (t.includes('order')) {
    return {
      text: 'Sales order SO-10045 created for customer C1002.',
      tools: [{ name: 'assistant.fulfilment.create_sales_order', input: { partyId: 'C1002' }, output: { orderId: 'SO-10045', status: 'ORDER_CREATED' } }],
    };
  }
  return { text: `I can help with that. (Mock response for: ${text})`, tools: [{ name: 'assistant.mock', input: { message: text }, output: { ok: true } }] };
}

export default function ChatApp() {
  const initialPrefs = useMemo(() => loadPreferences(), []);
  const [view, setView] = useState('login');
  const [configOpen, setConfigOpen] = useState(false);
  const [inspectorOpen, setInspectorOpen] = useState(false);
  const [helpOpen, setHelpOpen] = useState(false);
  const [endpoints, setEndpoints] = useState(endpointsFor());
  const [useMock, setUseMock] = useState(false);
  const [username, setUsername] = useState('admin');
  const [password, setPassword] = useState('ofbiz');
  const [error, setError] = useState('');
  const [token, setToken] = useState('');
  const [refreshToken, setRefreshToken] = useState('');
  const [sessionId, setSessionId] = useState('');
  const [messages, setMessages] = useState([]);
  const [input, setInput] = useState('');
  const [busy, setBusy] = useState(false);
  const [expandedTool, setExpandedTool] = useState(null);
  const [muted, setMuted] = useState(Boolean(initialPrefs.muted));
  const [listening, setListening] = useState(false);
  const [voiceError, setVoiceError] = useState('');
  // Read-aloud is governed by the saved preference only (auto or silent);
  // responses never trigger a consent prompt.
  const [readConsent, setReadConsent] = useState(initialPrefs.readAloud === 'off' ? 'off' : 'auto');
  const [speakingIndex, setSpeakingIndex] = useState(null);
  const [dictation, setDictation] = useState('');
  const [dataPopup, setDataPopup] = useState(null);
  const [formPopup, setFormPopup] = useState(null);
  const [role, setRole] = useState(String(RUNTIME_CONFIG.assistantRole || 'admin'));
  const [requireConfirmation, setRequireConfirmation] = useState(false);
  const [enterpriseOpen, setEnterpriseOpen] = useState(false);
  const [enterpriseTab, setEnterpriseTab] = useState('alerts');
  const [alerts, setAlerts] = useState([]);
  const [tickets, setTickets] = useState([]);
  const [analytics, setAnalytics] = useState(null);
  const [capabilities, setCapabilities] = useState(null);
  const [templates, setTemplates] = useState(() => loadTemplates());
  const [attachment, setAttachment] = useState(null);
  const [auditEntries, setAuditEntries] = useState([]);
  const [notice, setNotice] = useState('');
  const [suggestions, setSuggestions] = useState([]);
  const [theme, setTheme] = useState(initialPrefs.theme || 'dark');
  const [accessibilityProfile, setAccessibilityProfile] = useState(initialPrefs.accessibilityProfile || 'default');
  const [language, setLanguage] = useState(initialPrefs.language || 'en');
  const [offline, setOffline] = useState(Boolean(initialPrefs.offline));
  const [offlineSince, setOfflineSince] = useState(null);
  const [mobileNavOpen, setMobileNavOpen] = useState(false);
  const bottomRef = useRef(null);
  const recognizerRef = useRef(null);
  const mutedRef = useRef(muted);
  const consentRef = useRef(readConsent);
  const fileInputRef = useRef(null);
  const composerRef = useRef(null);
  const sendRef = useRef(null);

  useEffect(() => { sendRef.current = sendMessage; }, [sendMessage]);
  useEffect(() => { mutedRef.current = muted; }, [muted]);
  useEffect(() => { consentRef.current = readConsent; }, [readConsent]);
  useEffect(() => { bottomRef.current?.scrollIntoView?.({ behavior: 'smooth' }); }, [messages, busy]);
  useEffect(() => {
    const preset = ACCESSIBILITY_PROFILES[accessibilityProfile] || ACCESSIBILITY_PROFILES.default;
    document.documentElement.dataset.ofbizTheme = theme;
    document.documentElement.dataset.ofbizFontScale = String(preset.fontScale || 1);
    document.documentElement.dataset.ofbizReduceMotion = String(
      preset.reduceMotion || (accessibilityProfile === 'high_contrast' || theme === 'high-contrast'),
    );
    document.documentElement.classList.toggle('dark', theme !== 'light');
    savePreferences({ muted, readAloud: readConsent, theme, accessibilityProfile, language, offline });
  }, [muted, readConsent, theme, accessibilityProfile, language, offline]);

  const payloadPreview = useMemo(() => ({
    url: endpoints.chat,
    method: 'POST',
    headers: { 'Content-Type': 'application/json', ofbiztoken: token || '<token>', authendicated: token ? 'true' : 'false', refreshtoken: refreshToken || '<refresh>', ofbizrole: role },
    body: { user_id: username || 'admin', message: input || '<message>', session_id: sessionId || '<session>', role },
  }), [endpoints.chat, token, refreshToken, username, input, sessionId, role]);

  const visiblePrompts = useMemo(
    () => QUICK_PROMPTS.filter((p) => roleCan(role, p.operation)),
    [role],
  );
  const rolePermissions = ROLE_PERMISSIONS[role] || ROLE_PERMISSIONS.viewer;
  const completionSuggestions = useMemo(
    () => (input.trim().length >= 2 ? buildSuggestions(role, templates, input) : []),
    [input, role, templates],
  );

  async function handleLogin(e) {
    e?.preventDefault?.();
    setError('');
    if (!username.trim()) { setError('Please enter a valid OFBiz username.'); return; }
    if (!password) { setError('Password is required.'); return; }
    if (useMock) {
      setBusy(true);
      await new Promise((r) => setTimeout(r, 500));
      const sid = makeSessionId();
      setToken('mock-ofbiz-access-token');
      setRefreshToken('mock-ofbiz-refresh-token');
      setSessionId(sid);
      setMessages([{ role: 'assistant', text: `Welcome back, ${username}. Mock Demo Mode is active. Session ${sid} is ready. Requests are routed through the OFBiz Assistant service.` }]);
      setView('chat');
      setBusy(false);
      return;
    }
    setBusy(true);
    try {
      const basic = btoa(`${username}:${password}`);
      const res = await fetch(endpoints.auth, { method: 'POST', headers: { Authorization: `Basic ${basic}`, 'Content-Type': 'application/json' } });
      if (!res.ok) {
        let detail = '';
        try { detail = await res.text(); } catch {}
        throw new Error(`OFBiz auth HTTP ${res.status}: ${detail || res.statusText}`);
      }
      const data = await res.json();
      const access = data?.response?.accesstoken || data?.response?.access_token || data?.access_token;
      const refresh = data?.response?.refreshtoken || data?.response?.refresh_token || '';
      if (!access) throw new Error('Login succeeded but no token field was found in the response.');
      const sid = makeSessionId();
      setToken(access);
      setRefreshToken(refresh);
      setSessionId(sid);
      setMessages([{ role: 'assistant', text: `Welcome back, ${username}. Session ${sid} is ready. Requests are routed through the OFBiz Assistant service.` }]);
      setView('chat');
    } catch (err) {
      const msg = String(err?.message || err);
      if (msg.includes('Failed to fetch') || msg.includes('NetworkError') || err?.name === 'TypeError') {
        setError(`Cannot reach ${endpoints.auth}. Check the server, CORS/cert settings, or enable mock mode.`);
      } else {
        setError(msg);
      }
    } finally {
      setBusy(false);
    }
  }

  function handleSignOut() {
    stopSpeaking();
    setSpeakingIndex(null);
    recognizerRef.current?.stop?.();
    recognizerRef.current = null;
    setListening(false); setDataPopup(null); setFormPopup(null); setVoiceError('');
    setView('login'); setMessages([]); setInput(''); setToken(''); setRefreshToken(''); setSessionId(''); setError(''); setExpandedTool(null);
  }

  function toggleMute() {
    const next = !muted;
    setMuted(next);
    mutedRef.current = next;
    if (next) {
      stopSpeaking();
      setSpeakingIndex(null);
    }
  }

  function toggleMic() {
    setVoiceError('');
    if (listening && recognizerRef.current) {
      recognizerRef.current.stop?.();
      recognizerRef.current = null;
      setListening(false);
      return;
    }
    const rec = startRecognition({
      onTranscript: (text, isFinal) => {
        setInput(text);
        if (isFinal) {
          recognizerRef.current = null;
          setListening(false);
          // Editable transcription: dictation lands in the composer for review.
          setDictation(text);
          composerRef.current?.focus?.();
          sendRef.current?.(text);
        }
      },
      onError: (message) => {
        recognizerRef.current = null;
        setListening(false);
        setVoiceError(String(message || 'Speech input failed.'));
      },
      onEnd: () => {
        recognizerRef.current = null;
        setListening(false);
      },
    });
    if (rec) {
      recognizerRef.current = rec;
      setListening(true);
    }
  }

  function announceResponse(text, index = null, isApproval = false) {
    if (isApproval || mutedRef.current || consentRef.current !== 'auto' || !canSpeak()) return;
    speak(text);
    setSpeakingIndex(index);
  }

  function readMessage(text, index) {
    if (speakingIndex === index) {
      stopSpeaking();
      setSpeakingIndex(null);
      return;
    }
    if (mutedRef.current) { setVoiceError('Speaker is muted. Unmute to read messages aloud.'); return; }
    if (speak(text)) setSpeakingIndex(index);
  }

  function handleAssistantReply({ text, route = '', tools = [], data = null, isApproval = false }) {
    const candidate = safePlainReply(text);
    const dataset = extractStructuredData(data || {});
    // Structured records are displayed only in the Data Explorer popup; chat
    // bubbles contain plain English only.
    const plain = isStructuredReply(candidate)
      ? structuredChatMessage(dataset)
      : candidate;
    const form = dataset || data?.confirmation ? null : extractFormSpec(data || {}, plain);
    const audit = data?.audit || null;
    if (audit) setAuditEntries((prev) => [...prev, audit]);
    const nextIndex = messages.length + 1;
    setMessages((m) => [...m, {
      role: 'assistant', text: plain, route, tools, structuredData: dataset, formSpec: form,
      audit, auditId: audit?.request_id,
      confirmation: data?.confirmation || null,
      ticket: data?.ticket || null,
      documentFields: data?.document_fields || null,
      guardrails: data?.guardrails || [],
      lineage: data?.lineage || null,
      dataFreshness: data?.data_freshness || null,
    }]);
    if (data?.suggestions?.length) setSuggestions(data.suggestions);
    if (dataset) setDataPopup(dataset);
    else if (shouldOpenFormPopup(form)) setFormPopup(form);
    announceResponse(plain, nextIndex, isApproval || Boolean(data?.confirmation));
  }

  function applyChatResponse(data) {
    let textReply = data?.response ?? data?.reply ?? data?.message ?? safePlainReply(data);
    const route = data?.result?.routed_to || data?.result?.routed_domain || data?.result?.domain || '';
    handleAssistantReply({
      text: typeof textReply === 'string' ? textReply : safePlainReply(textReply),
      route,
      tools: data?.tools_used || [],
      data,
    });
  }

  async function executeChat(body) {
    if (offline) {
      setNotice('Offline mode is active. Reconnect to send requests to the assistant.');
      return null;
    }
    try {
      const res = await fetch(endpoints.chat, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json', ofbiztoken: token, authendicated: 'true',
          refreshtoken: refreshToken, ofbizrole: role,
        },
        body: JSON.stringify({
          user_id: username, session_id: sessionId, role, language,
          require_confirmation: requireConfirmation,
          ...body,
        }),
      });
      if (!res.ok) {
        const detail = await res.text().catch(() => '');
        setMessages((m) => [...m, { role: 'assistant', text: `API Request Failed (${res.status}): ${detail || res.statusText}`, dataFreshness: { state: 'stale' } }]);
        return null;
      }
      return await res.json();
    } catch (err) {
      setMessages((m) => [...m, { role: 'assistant', text: `API Request Failed: ${err?.message || err}`, dataFreshness: { state: 'stale' } }]);
      return null;
    } finally {
      setBusy(false);
    }
  }

  async function runCommand(command, extra = {}, { displayReply = false } = {}) {
    if (busy) return null;
    if (useMock) {
      if (command === 'alerts') setAlerts([{ id: 'mock:alert', category: 'shipment', severity: 'warning', title: 'Shipment 9998 is SHIPMENT_INPUT', detail: 'Order DEMO10090 | carrier UPS', recommended_action: 'Check shipment status and estimated delivery date.' }]);
      if (command === 'tickets') setTickets([{ ticket_id: 'OFC-MOCK01', status: 'open', domain: 'shipment', priority: 'urgent', summary: 'Mock escalation for delayed shipment', created_at: new Date().toISOString() }]);
      if (command === 'analytics') setAnalytics({ requests: 1, errors: 0, feedback: { positive: 0, negative: 0 }, confirmations: {}, by_domain: { shipment: 1 } });
      return {};
    }
    setBusy(true);
    const data = await executeChat({ command, message: '', ...extra });
    if (data) {
      if (data.capabilities) setCapabilities(data.capabilities);
      if (data.alerts) setAlerts(data.alerts);
      if (data.tickets) setTickets(data.tickets);
      if (data.analytics) setAnalytics(data.analytics);
      if (data.notifications) setCapabilities((c) => ({ ...(c || {}), notifications: data.notifications }));
      if (data.action_log) setCapabilities((c) => ({ ...(c || {}), action_log: data.action_log }));
      if (displayReply && data.reply) {
        handleAssistantReply({ text: data.reply, route: `assistant:${command}`, data });
      }
    }
    return data;
  }

  async function loadAlerts() { const data = await runCommand('alerts'); if (data) setAlerts(data.alerts || []); }
  async function loadTickets() { const data = await runCommand('tickets'); if (data) setTickets(data.tickets || []); }
  async function loadAnalytics() { const data = await runCommand('analytics'); if (data) setAnalytics(data.analytics || data.result?.metrics || null); }

  function openHub(tab = 'alerts') {
    setEnterpriseTab(tab);
    setEnterpriseOpen(true);
    if (tab === 'alerts') loadAlerts();
    if (tab === 'tickets') loadTickets();
    if (tab === 'analytics') loadAnalytics();
    if (tab === 'governance' && !capabilities) runCommand('capabilities');
  }

  async function resolveConfirmation(spec, decision) {
    if (busy || useMock) return;
    setBusy(true);
    const data = await executeChat({
      action_id: spec.confirmation_id,
      user_decision: decision,
      message: '',
    });
    if (data) applyChatResponse(data);
  }

  function updateTemplates(next) {
    setTemplates(next);
    saveTemplates(next);
  }

  function saveQueryAsTemplate(query) {
    const q = String(query || '').trim();
    if (!q) return;
    const name = q.length > 46 ? `${q.slice(0, 46)}...` : q;
    const next = [...templates, { id: `tpl_${Date.now()}_${Math.random().toString(36).slice(2, 6)}`, name, query: q }];
    updateTemplates(next);
    setNotice(`Saved template "${name}".`);
  }

  function addTemplate({ name, query }) {
    if (!name?.trim() || !query?.trim()) return;
    updateTemplates([...templates, { id: `tpl_${Date.now()}_${Math.random().toString(36).slice(2, 6)}`, name: name.trim(), query: query.trim() }]);
    setNotice(`Saved template "${name.trim()}".`);
  }

  function runTemplate(template) {
    setEnterpriseOpen(false);
    const spec = templateFormSpec(template);
    if (spec) { spec.mode = 'template'; setFormPopup(spec); }
    else sendMessage(template.query);
  }

  function downloadTranscript() {
    downloadFile(formatTranscript(messages, auditEntries), `ofbiz-transcript-${sessionId || 'session'}.md`, 'text/markdown;charset=utf-8');
    setNotice('Conversation transcript downloaded.');
  }

  async function sendFeedback(rating) {
    const data = await runCommand('feedback', { user_decision: rating, message: rating });
    if (data) setNotice('Thank you — your feedback was recorded.');
  }

  async function governedExport(dataset, filteredRows) {
    const csv = toCsv(dataset, filteredRows);
    const data = await runCommand('export_governed', { message: csv, action_id: `${dataset.subject || 'ofbiz'}.csv` });
    if (data?.export_content) {
      downloadFile(data.export_content, `${dataset.subject || 'ofbiz'}-governed.csv`, 'text/csv;charset=utf-8');
      setNotice(`Governed export watermarked and audited (${data.export?.id}).`);
    }
  }

  function drillDown(row) {
    setDataPopup(null);
    const ids = Object.entries(row || {})
      .filter(([k, v]) => k.toLowerCase().endsWith('id') && v)
      .slice(0, 3)
      .map(([, v]) => String(v));
    const subject = ids.length ? ids.join(', ') : Object.values(row || {}).slice(0, 2).join(', ');
    sendMessage(`Show full details and related records for ${subject}.`);
  }

  function showHelp() {
    const buttons = visiblePrompts.slice(0, 4).map((b) => b.label).join(', ');
    setMessages((m) => [...m, {
      role: 'assistant',
      text: `Contextual help (role: ${role}, max bulk: ${rolePermissions.maxBulk}): ask in plain English about orders, shipments, invoices, inventory, catalog, parties, purchasing, HR or work efforts. Structured records open in a separate popup; chat stays plain English. Available quick operations: ${buttons}. Use Enterprise Hub for alerts, schedules, templates, anomalies, lineage, bulk operations, delegation, connectors and action logs.`,
    }]);
    setHelpOpen(true);
  }

  async function escalateToHuman() {
    const data = await runCommand('escalate', { message: 'User requested human assistance from the chat header.' }, { displayReply: true });
    if (data) openHub('tickets');
  }

  function applyAccessibilityProfile(name) {
    const preset = ACCESSIBILITY_PROFILES[name];
    if (!preset) return;
    setAccessibilityProfile(name);
    setTheme(preset.theme);
    if (useMock) setNotice(`Saved accessibility profile "${name}".`);
    else runCommand('accessibility_profile', { message: name });
  }

  function setLanguagePreference(lang) {
    setLanguage(lang);
    if (!useMock) runCommand('language', { message: lang });
  }

  function toggleOffline() {
    setOffline((prev) => {
      const next = !prev;
      setOfflineSince(next ? new Date().toISOString() : null);
      setNotice(next ? 'Offline mode enabled. Showing cached conversation with stale indicators.' : 'Reconnected. Live OFBiz assistant data restored.');
      return next;
    });
  }

  async function handleAttachmentChange(e) {
    const file = e?.target?.files?.[0];
    if (!file) return;
    const meta = await extractDocumentText(file);
    setAttachment(meta);
    setNotice(`Attached ${meta.name} (${meta.size} bytes). Ask the assistant to use it.`);
    if (fileInputRef.current) fileInputRef.current.value = '';
  }

  async function sendMessage(text, extraBody = {}) {
    const msg = (text ?? input).trim();
    if (!msg || busy) return;
    setInput(''); setError(''); setNotice(''); setDictation('');
    setMessages((m) => [...m, { role: 'user', text: msg }]);
    const pendingAttachment = attachment;
    if (pendingAttachment) setAttachment(null);
    if (offline) {
      setMessages((m) => [...m, { role: 'assistant', text: 'Offline mode: your message was saved locally. Reconnect to send it to the assistant.', dataFreshness: { state: 'stale' } }]);
      return;
    }
    setBusy(true);
    try {
      if (useMock) {
        await new Promise((r) => setTimeout(r, 1200));
        const reply = mockReplyFor(msg);
        handleAssistantReply({ text: reply.text, tools: reply.tools, data: reply });
      } else {
        const data = await executeChat({
          message: msg,
          ...(pendingAttachment ? { attachments: [pendingAttachment] } : {}),
          ...extraBody,
        });
        if (data) applyChatResponse(data);
      }
    } finally {
      setBusy(false);
    }
  }


  if (view === 'login') {
    return (
      <div className="ofbiz-app min-h-screen bg-light-surface dark:bg-dark-surface text-light-on-surface dark:text-dark-on-surface flex items-center justify-center p-6" data-touch="true">
        <div className="w-full max-w-xl bg-light-surface-container-lowest dark:bg-dark-surface-container-low border border-light-outline-variant dark:border-dark-outline-variant rounded-xl p-8 shadow-sm">
          <div className="flex items-start justify-between gap-4 mb-6">
            <div>
              <div className="flex items-center gap-gutter-sm mb-2">
                <span className="material-symbols-outlined text-[20px] text-light-primary dark:text-dark-primary" aria-hidden="true">smart_toy</span>
                <p className="text-label-md font-label uppercase tracking-wider text-light-primary dark:text-dark-primary">OFBiz Assistant</p>
              </div>
              <h1 className="font-headline text-headline-lg text-light-on-surface dark:text-dark-on-surface">OFBiz AI Agent Portal</h1>
              <p className="text-body-sm text-light-on-surface-variant dark:text-dark-on-surface-variant mt-1">Sign in to start an authenticated assistant session.</p>
            </div>
            <button type="button" onClick={() => setConfigOpen(true)} className="px-gutter-md py-gutter-sm rounded bg-light-surface-container-low dark:bg-dark-surface-container border border-light-outline-variant dark:border-dark-outline-variant text-label-md font-label hover:bg-light-surface-container dark:hover:bg-dark-surface-container-high">API Config</button>
          </div>
          <div className="text-body-sm text-light-on-surface-variant dark:text-dark-on-surface-variant mb-4 space-y-1 font-mono">
            <div>Assistant: <span className="text-light-on-surface dark:text-dark-on-surface">{assistantBase()}</span></div>
            <div>Auth: <span className="text-light-on-surface dark:text-dark-on-surface">{endpoints.auth}</span></div>
            <div>Chat: <span className="text-light-on-surface dark:text-dark-on-surface">{endpoints.chat}</span></div>
          </div>
          {error && <div role="alert" className="mb-4 rounded border border-light-error dark:border-dark-error bg-light-error-container dark:bg-dark-error-container px-gutter-md py-gutter-sm text-body-sm text-light-error dark:text-dark-on-error-container">{error}</div>}
          <form onSubmit={handleLogin} className="space-y-4">
            <label className="block">
              <span className="text-label-lg font-label text-light-on-surface dark:text-dark-on-surface">Username</span>
              <input value={username} onChange={(e) => setUsername(e.target.value)} placeholder="e.g., admin" className="mt-1 w-full rounded bg-light-surface-container-lowest dark:bg-dark-surface-container border border-light-outline-variant dark:border-dark-outline-variant px-gutter-md py-gutter-sm text-body-md outline-none focus:border-light-primary dark:focus:border-dark-primary" />
            </label>
            <label className="block">
              <span className="text-label-lg font-label text-light-on-surface dark:text-dark-on-surface">Password</span>
              <input type="password" value={password} onChange={(e) => setPassword(e.target.value)} placeholder="Enter OFBiz password" className="mt-1 w-full rounded bg-light-surface-container-lowest dark:bg-dark-surface-container border border-light-outline-variant dark:border-dark-outline-variant px-gutter-md py-gutter-sm text-body-md outline-none focus:border-light-primary dark:focus:border-dark-primary" />
            </label>
            <button type="submit" disabled={busy} className="w-full rounded bg-light-primary dark:bg-dark-primary text-light-on-primary dark:text-dark-on-primary hover:bg-light-primary-container disabled:opacity-60 px-gutter-md py-gutter-sm font-label text-label-lg">
              {busy ? 'Connecting...' : 'Start Authendicated Session'}
            </button>
          </form>
          <p className="mt-4 text-body-sm text-light-on-surface-variant dark:text-dark-on-surface-variant">Use API Config to change the assistant endpoint or enable mock mode before login.</p>
        </div>
        {configOpen && (
          <div className="fixed inset-0 bg-black/50 flex items-center justify-center p-4 z-50" role="dialog" aria-modal="true" aria-label="Pre-Login Endpoint Configuration">
            <div className="w-full max-w-lg bg-light-surface-container-lowest dark:bg-dark-surface-container-low border border-light-outline-variant dark:border-dark-outline-variant rounded-xl p-6 space-y-4">
              <div className="flex items-center justify-between">
                <h2 className="font-headline text-headline-sm text-light-on-surface dark:text-dark-on-surface">Pre-Login Endpoint Configuration</h2>
                <button type="button" onClick={() => setConfigOpen(false)} className="text-label-md text-light-on-surface-variant dark:text-dark-on-surface-variant hover:text-light-on-surface">Close</button>
              </div>
              <label className="block"><span className="text-label-md text-light-on-surface-variant dark:text-dark-on-surface-variant">Auth Endpoint</span><input value={endpoints.auth} onChange={(e) => setEndpoints({ ...endpoints, auth: e.target.value })} className="mt-1 w-full rounded bg-light-surface-container-low dark:bg-dark-surface-container border border-light-outline-variant dark:border-dark-outline-variant px-gutter-sm py-gutter-xs text-body-sm" /></label>
              <label className="block"><span className="text-label-md text-light-on-surface-variant dark:text-dark-on-surface-variant">Refresh Endpoint</span><input value={endpoints.refresh} onChange={(e) => setEndpoints({ ...endpoints, refresh: e.target.value })} className="mt-1 w-full rounded bg-light-surface-container-low dark:bg-dark-surface-container border border-light-outline-variant dark:border-dark-outline-variant px-gutter-sm py-gutter-xs text-body-sm" /></label>
              <label className="block"><span className="text-label-md text-light-on-surface-variant dark:text-dark-on-surface-variant">Chat Endpoint</span><input value={endpoints.chat} onChange={(e) => setEndpoints({ ...endpoints, chat: e.target.value })} className="mt-1 w-full rounded bg-light-surface-container-low dark:bg-dark-surface-container border border-light-outline-variant dark:border-dark-outline-variant px-gutter-sm py-gutter-xs text-body-sm" /></label>
              <label className="flex items-center gap-2 text-body-sm text-light-on-surface dark:text-dark-on-surface">
                <input type="checkbox" checked={useMock} onChange={(e) => setUseMock(e.target.checked)} className="rounded border-light-outline text-light-primary focus:ring-light-primary" />
                Use Interactive Mock Mode
              </label>
              {(RUNTIME_CONFIG.mcpServerUrl || RUNTIME_CONFIG.knowledgeMcpUrl || RUNTIME_CONFIG.litellmProxyUrl) && (
                <div className="rounded border border-light-outline-variant dark:border-dark-outline-variant bg-light-surface-container-low dark:bg-dark-surface-container p-3 text-xs text-light-on-surface-variant dark:text-dark-on-surface-variant space-y-1">
                  <div className="text-light-on-surface dark:text-dark-on-surface font-medium mb-1">Deployed Services</div>
                  {RUNTIME_CONFIG.mcpServerUrl && <div>MCP Server: <span className="text-light-on-surface dark:text-dark-on-surface">{RUNTIME_CONFIG.mcpServerUrl}</span></div>}
                  {RUNTIME_CONFIG.knowledgeMcpUrl && <div>Knowledge MCP: <span className="text-light-on-surface dark:text-dark-on-surface">{RUNTIME_CONFIG.knowledgeMcpUrl}</span></div>}
                  {RUNTIME_CONFIG.litellmProxyUrl && <div>LiteLLM Proxy: <span className="text-light-on-surface dark:text-dark-on-surface">{RUNTIME_CONFIG.litellmProxyUrl}</span></div>}
                  {RUNTIME_CONFIG.litellmModel && <div>Super Agent Model: <span className="text-light-on-surface dark:text-dark-on-surface">{RUNTIME_CONFIG.litellmModel}</span></div>}
                </div>
              )}
              <div className="flex justify-end"><button type="button" onClick={() => setConfigOpen(false)} className="px-gutter-md py-gutter-sm rounded bg-light-primary dark:bg-dark-primary text-light-on-primary dark:text-dark-on-primary font-label text-label-lg">Done</button></div>
            </div>
          </div>
        )}
      </div>
    );
  }

  return (
    <div className="ofbiz-app ofbiz-chat-shell bg-light-surface dark:bg-dark-surface text-light-on-surface dark:text-dark-on-surface font-body antialiased" data-touch="true">
      <a href="#ofbiz-chat-main" className="ofbiz-skip-link">Skip to conversation</a>
      <div className="flex-1 min-h-0 flex flex-col">
        <header className="shrink-0 bg-light-surface-container-lowest dark:bg-dark-surface-container-low border-b border-light-outline-variant dark:border-dark-outline-variant px-gutter-lg py-gutter-md">
          <div className="max-w-7xl mx-auto flex flex-wrap items-center justify-between gap-gutter-md">
            <div className="flex flex-col gap-gutter-xs">
              <div className="flex items-center gap-gutter-sm">
                <span className="material-symbols-outlined text-[20px] text-light-primary dark:text-dark-primary" aria-hidden="true">smart_toy</span>
                <span className="font-label text-label-md text-light-primary dark:text-dark-primary uppercase tracking-wider">OFBiz Assistant Portal</span>
              </div>
              <div className="flex flex-wrap items-center gap-gutter-sm">
                <h1 className="font-headline text-headline-md text-light-on-surface dark:text-dark-on-surface">Session: {sessionId}</h1>
                <span className="font-mono text-mono-sm px-gutter-sm py-gutter-xs rounded-sm bg-light-surface-container dark:bg-dark-surface-container text-light-on-surface-variant dark:text-dark-on-surface-variant">{username}</span>
                {useMock && <span className="text-xs px-2 py-1 rounded bg-amber-100 text-amber-900 border border-amber-300">Mock Demo Mode</span>}
              </div>
            </div>
            <div className="flex flex-wrap items-center gap-gutter-sm">
              <button type="button" onClick={() => setMobileNavOpen((v) => !v)} className="lg:hidden inline-flex items-center h-9 px-gutter-sm rounded bg-light-surface-container-low dark:bg-dark-surface-container border border-light-outline-variant dark:border-dark-outline-variant font-label text-label-md" aria-label="Toggle controls" aria-expanded={mobileNavOpen}>Menu</button>
              <button type="button" onClick={toggleMic} title={listening ? 'Stop Listening' : 'Speak Query'} aria-label={listening ? 'Stop Listening' : 'Speak Query'} className={`inline-flex items-center gap-gutter-xs h-9 px-gutter-sm rounded border font-label text-label-md transition-colors ${listening ? 'bg-light-primary dark:bg-dark-primary text-light-on-primary dark:text-dark-on-primary border-light-primary dark:border-dark-primary' : 'bg-light-surface-container-low dark:bg-dark-surface-container border-light-outline-variant dark:border-dark-outline-variant text-light-on-surface dark:text-dark-on-surface hover:bg-light-surface-container dark:hover:bg-dark-surface-container-high'}`}>
                <span className="material-symbols-outlined text-[18px]" aria-hidden="true">{listening ? 'mic_off' : 'mic'}</span>
                <span>{listening ? 'Stop Listening' : 'Speak Query'}</span>
              </button>
              <button type="button" onClick={toggleMute} title={muted ? 'Unmute Speaker' : 'Mute Speaker'} aria-label={muted ? 'Unmute Speaker' : 'Mute Speaker'} className={`inline-flex items-center gap-gutter-xs h-9 px-gutter-sm rounded border font-label text-label-md ${muted ? 'bg-light-error-container dark:bg-dark-error-container text-light-error dark:text-dark-error border-light-error/30 dark:border-dark-error/30' : 'bg-light-surface-container-low dark:bg-dark-surface-container border-light-outline-variant dark:border-dark-outline-variant text-light-on-surface dark:text-dark-on-surface hover:bg-light-surface-container dark:hover:bg-dark-surface-container-high'}`}>
                <span className="material-symbols-outlined text-[18px]" aria-hidden="true">{muted ? 'volume_off' : 'volume_up'}</span>
                <span>{muted ? 'Unmute Speaker' : 'Mute Speaker'}</span>
              </button>
              <label className="inline-flex items-center gap-gutter-xs h-9 px-gutter-sm rounded bg-light-surface-container-low dark:bg-dark-surface-container border border-light-outline-variant dark:border-dark-outline-variant">
                <span className="font-label text-label-md text-light-on-surface-variant dark:text-dark-on-surface-variant">Role</span>
                <select aria-label="Assistant role" value={role} onChange={(e) => setRole(e.target.value)} className="bg-transparent border-0 p-0 pr-6 text-label-md font-label text-light-on-surface dark:text-dark-on-surface focus:ring-0">
                  {ROLES.map((r) => <option key={r.value} value={r.value}>{r.label}</option>)}
                </select>
              </label>
              <label className="inline-flex items-center gap-gutter-xs h-9 px-gutter-sm rounded bg-light-surface-container-low dark:bg-dark-surface-container border border-light-outline-variant dark:border-dark-outline-variant">
                <span className="font-label text-label-md text-light-on-surface-variant dark:text-dark-on-surface-variant">Theme</span>
                <select aria-label="Theme" value={theme} onChange={(e) => setTheme(e.target.value)} className="bg-transparent border-0 p-0 pr-6 text-label-md font-label text-light-on-surface dark:text-dark-on-surface focus:ring-0">
                  <option value="light">Light</option>
                  <option value="dark">Dark</option>
                  <option value="high-contrast">High Contrast</option>
                </select>
              </label>
              <label className="inline-flex items-center gap-gutter-xs h-9 px-gutter-sm rounded bg-light-surface-container-low dark:bg-dark-surface-container border border-light-outline-variant dark:border-dark-outline-variant">
                <span className="font-label text-label-md text-light-on-surface-variant dark:text-dark-on-surface-variant">Accessibility</span>
                <select aria-label="Saved accessibility profile" value={accessibilityProfile} onChange={(e) => applyAccessibilityProfile(e.target.value)} className="bg-transparent border-0 p-0 pr-6 text-label-md font-label text-light-on-surface dark:text-dark-on-surface focus:ring-0">
                  {Object.entries(ACCESSIBILITY_PROFILES).map(([k, p]) => <option key={k} value={k}>{p.label}</option>)}
                </select>
              </label>
              <label className="inline-flex items-center gap-gutter-xs h-9 px-gutter-sm rounded bg-light-surface-container-low dark:bg-dark-surface-container border border-light-outline-variant dark:border-dark-outline-variant">
                <span className="font-label text-label-md text-light-on-surface-variant dark:text-dark-on-surface-variant">Language</span>
                <select aria-label="Response language" value={language} onChange={(e) => setLanguagePreference(e.target.value)} className="bg-transparent border-0 p-0 pr-6 text-label-md font-label text-light-on-surface dark:text-dark-on-surface focus:ring-0">
                  {[['en','English'],['es','Español'],['fr','Français'],['de','Deutsch']].map(([k,label]) => <option key={k} value={k}>{label}</option>)}
                </select>
              </label>
              <button type="button" onClick={() => openHub('alerts')} className="inline-flex items-center gap-gutter-xs h-9 px-gutter-md rounded bg-light-primary dark:bg-dark-primary text-light-on-primary dark:text-dark-on-primary font-label text-label-md hover:bg-light-primary-container">
                <span className="material-symbols-outlined text-[18px]" aria-hidden="true">hub</span>
                <span>Enterprise Hub{alerts.length ? ` (${alerts.length})` : ''}</span>
              </button>
              <button type="button" onClick={showHelp} aria-label="Contextual help" className="inline-flex items-center h-9 px-gutter-sm rounded bg-light-surface-container-low dark:bg-dark-surface-container border border-light-outline-variant dark:border-dark-outline-variant font-label text-label-md hover:bg-light-surface-container">Help</button>
              <button type="button" onClick={escalateToHuman} className="inline-flex items-center gap-gutter-xs h-9 px-gutter-sm rounded bg-light-surface-container-lowest dark:bg-dark-surface-container border border-light-outline-variant dark:border-dark-outline-variant font-label text-label-md hover:bg-light-surface-container-low">
                <span className="material-symbols-outlined text-[18px] text-light-warning dark:text-dark-warning" aria-hidden="true">support_agent</span>
                <span>Escalate</span>
              </button>
              <button type="button" onClick={toggleOffline} className="inline-flex items-center h-9 px-gutter-sm rounded bg-light-surface-container-low dark:bg-dark-surface-container border border-light-outline-variant dark:border-dark-outline-variant font-label text-label-md hover:bg-light-surface-container">{offline ? 'Go Online' : 'Offline Mode'}</button>
              <button type="button" onClick={downloadTranscript} className="inline-flex items-center h-9 px-gutter-sm rounded bg-light-surface-container-low dark:bg-dark-surface-container border border-light-outline-variant dark:border-dark-outline-variant font-label text-label-md hover:bg-light-surface-container">Transcript</button>
              <button type="button" onClick={() => setInspectorOpen(true)} className="inline-flex items-center h-9 px-gutter-sm rounded bg-light-surface-container-low dark:bg-dark-surface-container border border-light-outline-variant dark:border-dark-outline-variant font-label text-label-md hover:bg-light-surface-container">Inspect Payload</button>
              <button type="button" onClick={() => { stopSpeaking(); setSpeakingIndex(null); setDataPopup(null); setFormPopup(null); setMessages([{ role: 'assistant', text: 'Conversation cleared.' }]); setExpandedTool(null); }} title="Clear Chat History" className="inline-flex items-center h-9 px-gutter-sm rounded bg-light-surface-container-low dark:bg-dark-surface-container border border-light-outline-variant dark:border-dark-outline-variant font-label text-label-md hover:bg-light-surface-container">Clear</button>
              <button type="button" onClick={handleSignOut} title="Sign Out" className="inline-flex items-center h-9 px-gutter-sm rounded text-light-error dark:text-dark-error font-label text-label-md hover:bg-light-error-container dark:hover:bg-dark-error-container">Sign Out</button>
            </div>
          </div>
        </header>

        <div className="flex-1 min-h-0 w-full max-w-7xl mx-auto px-gutter-lg py-gutter-md flex flex-col gap-gutter-md overflow-y-auto lg:overflow-hidden ofbiz-chat-scroll">
          {alerts.length > 0 && !enterpriseOpen && !offline && (
            <div role="status" className="rounded-md bg-light-surface-container-lowest dark:bg-dark-surface-container-low border border-light-outline-variant dark:border-dark-outline-variant px-gutter-md py-gutter-sm flex flex-wrap items-center justify-between gap-gutter-md">
              <div className="flex items-center gap-gutter-sm">
                <span className="material-symbols-outlined text-[20px] text-light-warning dark:text-dark-warning" aria-hidden="true">notifications_active</span>
                <p className="text-body-sm text-light-on-surface dark:text-dark-on-surface">Proactive OFBiz digest: {alerts.length} alert(s) across shipments, AR invoices, and inventory.</p>
              </div>
              <div className="flex items-center gap-gutter-sm">
                <button type="button" onClick={() => openHub('alerts')} className="px-gutter-sm py-gutter-xs rounded bg-light-surface-container-low dark:bg-dark-surface-container border border-light-outline-variant dark:border-dark-outline-variant text-light-primary dark:text-dark-primary font-label text-label-md hover:bg-light-surface-container">View alerts</button>
                <button type="button" onClick={() => setAlerts([])} className="px-gutter-sm py-gutter-xs rounded text-light-on-surface-variant dark:text-dark-on-surface-variant font-label text-label-md hover:bg-light-surface-container-low">Dismiss</button>
              </div>
            </div>
          )}
          {voiceError && <div role="alert" className="rounded border border-light-warning dark:border-dark-warning bg-amber-50 dark:bg-amber-900/20 px-gutter-md py-gutter-sm text-body-sm text-light-warning dark:text-dark-warning">{voiceError}</div>}
          {notice && <div role="status" aria-live="polite" className="rounded border border-light-primary/30 dark:border-dark-primary/30 bg-light-surface-container-low dark:bg-dark-surface-container px-gutter-md py-gutter-sm text-body-sm text-light-on-surface dark:text-dark-on-surface flex items-center justify-between gap-2"><span>{notice}</span><button type="button" onClick={() => setNotice('')} className="text-light-on-surface-variant dark:text-dark-on-surface-variant">Dismiss</button></div>}
          {offline && <div role="status" className="rounded border border-light-warning dark:border-dark-warning bg-amber-50 dark:bg-amber-900/20 px-gutter-md py-gutter-sm text-body-sm text-light-warning dark:text-dark-warning flex flex-wrap items-center justify-between gap-2"><span>Offline / mobile mode: showing cached conversation. Data is stale{sinceString(offlineSince)}. No live OFBiz calls are made until you reconnect.</span><button type="button" onClick={toggleOffline} className="px-gutter-sm py-gutter-xs rounded border border-light-outline-variant dark:border-dark-outline-variant">Reconnect</button></div>}
          {helpOpen && <div className="rounded border border-light-primary/30 dark:border-dark-primary/30 bg-light-surface-container-low dark:bg-dark-surface-container p-gutter-md text-body-sm"><div className="flex items-center justify-between gap-2 mb-1"><strong>Accessibility & voice shortcuts</strong><button type="button" onClick={() => setHelpOpen(false)} className="text-light-on-surface-variant dark:text-dark-on-surface-variant">Close help</button></div><p>Speak Query dictates into the editable composer; review and click Send. Read-aloud follows the Governance option (Auto read or Silent) with no consent prompt; use Mute Speaker to suppress audio. Per-message Read/Stop reading controls are on every reply. Structured records appear only in the Data Explorer popup with sort, filters, pagination, export and drill-down. All dialogs close with Escape.</p></div>}

          <div className="grid grid-cols-1 lg:grid-cols-4 gap-gutter-md items-start lg:items-stretch lg:h-full min-h-0">
            <aside className={`${mobileNavOpen ? 'block' : 'hidden'} lg:block lg:col-span-1 flex flex-col gap-gutter-md lg:h-full lg:min-h-0 lg:overflow-y-auto ofbiz-chat-scroll`} aria-label="Assistant controls">
              <section className="rounded-md bg-light-surface-container-lowest dark:bg-dark-surface-container-low border border-light-outline-variant dark:border-dark-outline-variant p-gutter-md flex flex-col gap-gutter-sm">
                <h2 className="font-title text-title-md text-light-on-surface dark:text-dark-on-surface">Session info</h2>
                <dl className="flex flex-col gap-gutter-xs text-body-sm">
                  <div className="flex items-center justify-between gap-gutter-sm"><dt className="text-light-on-surface-variant dark:text-dark-on-surface-variant">User</dt><dd className="font-mono text-mono-sm text-light-on-surface dark:text-dark-on-surface">{username}</dd></div>
                  <div className="flex items-center justify-between gap-gutter-sm"><dt className="text-light-on-surface-variant dark:text-dark-on-surface-variant">Service</dt><dd className="text-light-on-surface dark:text-dark-on-surface">All OFBiz domains</dd></div>
                  <div className="flex items-center justify-between gap-gutter-sm"><dt className="text-light-on-surface-variant dark:text-dark-on-surface-variant">Mode</dt><dd className="text-light-on-surface dark:text-dark-on-surface">{useMock ? `Mock OFBiz Token: ${token}` : offline ? `Offline (stale cache)${sinceString(offlineSince)}` : `Live token: ${token ? token.slice(0, 18) + "..." : "none"}`}</dd></div><div className="flex items-center justify-between gap-gutter-sm"><dt className="text-light-on-surface-variant dark:text-dark-on-surface-variant">Connection</dt><dd className="inline-flex items-center gap-gutter-xs font-label text-label-md text-light-success dark:text-dark-success"><span className="material-symbols-outlined text-[16px]" aria-hidden="true">{offline ? 'cloud_off' : 'check_circle'}</span>{useMock ? 'Mock' : offline ? 'Offline' : 'Live token'}</dd></div>
                </dl>
              </section>

              <section className="rounded-md bg-light-surface-container-lowest dark:bg-dark-surface-container-low border border-light-outline-variant dark:border-dark-outline-variant p-gutter-md flex flex-col gap-gutter-sm">
                <h2 className="font-title text-title-md text-light-on-surface dark:text-dark-on-surface">Governance &amp; audio</h2>
                <p className="text-body-sm text-light-on-surface-variant dark:text-dark-on-surface-variant">Role: <span className="font-medium text-light-on-surface dark:text-dark-on-surface">{role}</span> · Max bulk: <span className="font-mono text-mono-sm tabular-nums">{rolePermissions.maxBulk}</span></p>
                <label className="flex items-center gap-gutter-sm text-body-sm text-light-on-surface dark:text-dark-on-surface cursor-pointer">
                  <input type="checkbox" checked={requireConfirmation} onChange={(e) => setRequireConfirmation(e.target.checked)} className="rounded border-light-outline text-light-primary focus:ring-light-primary" />
                  <span>Require confirmation for writes</span>
                </label>
                <label className="flex flex-col gap-gutter-xs">
                  <span className="font-label text-label-md text-light-on-surface-variant dark:text-dark-on-surface-variant">Read aloud</span>
                  <select aria-label="Read aloud preference" value={readConsent} onChange={(e) => setReadConsent(e.target.value)} className="w-full rounded bg-light-surface-container-low dark:bg-dark-surface-container border border-light-outline-variant dark:border-dark-outline-variant text-body-sm text-light-on-surface dark:text-dark-on-surface px-gutter-sm py-gutter-xs focus:border-light-primary focus:ring-light-primary">
                    <option value="auto">Auto read</option>
                    <option value="off">Silent</option>
                  </select>
                </label>
                <div className="flex flex-wrap gap-gutter-xs pt-gutter-xs">
                  <button type="button" onClick={() => openHub('alerts')} className="px-gutter-sm py-gutter-xs rounded-sm bg-light-surface-container-low dark:bg-dark-surface-container border border-light-outline-variant dark:border-dark-outline-variant text-label-md font-label hover:bg-light-surface-container">Alerts</button>
                  <button type="button" onClick={() => openHub('schedules')} className="px-gutter-sm py-gutter-xs rounded-sm bg-light-surface-container-low dark:bg-dark-surface-container border border-light-outline-variant dark:border-dark-outline-variant text-label-md font-label hover:bg-light-surface-container">Schedules</button>
                  <button type="button" onClick={() => openHub('tickets')} className="px-gutter-sm py-gutter-xs rounded-sm bg-light-surface-container-low dark:bg-dark-surface-container border border-light-outline-variant dark:border-dark-outline-variant text-label-md font-label hover:bg-light-surface-container">Tickets</button>
                  <button type="button" onClick={() => openHub('analytics')} className="px-gutter-sm py-gutter-xs rounded-sm bg-light-surface-container-low dark:bg-dark-surface-container border border-light-outline-variant dark:border-dark-outline-variant text-label-md font-label hover:bg-light-surface-container">Analytics</button>
                  <button type="button" onClick={() => openHub('templates')} className="px-gutter-sm py-gutter-xs rounded-sm bg-light-surface-container-low dark:bg-dark-surface-container border border-light-outline-variant dark:border-dark-outline-variant text-label-md font-label hover:bg-light-surface-container">Templates ({templates.length})</button>
                  <button type="button" onClick={() => openHub('governance')} className="px-gutter-sm py-gutter-xs rounded-sm bg-light-surface-container-low dark:bg-dark-surface-container border border-light-outline-variant dark:border-dark-outline-variant text-label-md font-label hover:bg-light-surface-container">Governance</button>
                  <button type="button" onClick={() => openHub('action_log')} className="px-gutter-sm py-gutter-xs rounded-sm bg-light-surface-container-low dark:bg-dark-surface-container border border-light-outline-variant dark:border-dark-outline-variant text-label-md font-label hover:bg-light-surface-container">Action Log</button>
                </div>
              </section>

              <section className="rounded-md bg-light-surface-container-lowest dark:bg-dark-surface-container-low border border-light-outline-variant dark:border-dark-outline-variant p-gutter-md flex flex-col gap-gutter-sm">
                <h2 className="font-title text-title-md text-light-on-surface dark:text-dark-on-surface">Document attachment</h2>
                <input ref={fileInputRef} type="file" aria-label="Attach document" accept=".txt,.csv,.md,.json,.xml,.log,.pdf,text/plain,application/json,application/pdf" onChange={handleAttachmentChange} className="w-full text-xs text-light-on-surface dark:text-dark-on-surface file:mr-2 file:px-2 file:py-1 file:rounded file:border-0 file:bg-light-surface-container dark:file:bg-dark-surface-container-high file:text-light-on-surface dark:file:text-dark-on-surface" />
                {attachment && (
                  <div className="rounded bg-light-surface-container-low dark:bg-dark-surface-container border border-light-outline-variant dark:border-dark-outline-variant px-gutter-sm py-gutter-xs flex items-center justify-between gap-gutter-sm">
                    <div className="flex items-center gap-gutter-xs min-w-0">
                      <span className="material-symbols-outlined text-[16px] text-light-primary dark:text-dark-primary" aria-hidden="true">description</span>
                      <span className="font-mono text-mono-sm text-light-on-surface dark:text-dark-on-surface truncate">{attachment.name}</span>
                    </div>
                    <button type="button" onClick={() => setAttachment(null)} aria-label="Remove attachment" className="text-label-md font-label text-light-on-surface-variant dark:text-dark-on-surface-variant hover:text-light-error">Remove</button>
                  </div>
                )}
                <p className="text-body-sm text-light-on-surface-variant dark:text-dark-on-surface-variant">Extracted text prefills queries and multi-value forms.</p>
              </section>

              <section className="rounded-md bg-light-surface-container-lowest dark:bg-dark-surface-container-low border border-light-outline-variant dark:border-dark-outline-variant p-gutter-md flex flex-col gap-gutter-sm">
                <div className="flex items-center justify-between gap-gutter-sm">
                  <h2 className="font-title text-title-md text-light-on-surface dark:text-dark-on-surface">Quick operations</h2>
                  <span className="font-label text-label-md text-light-on-surface-variant dark:text-dark-on-surface-variant">{role}</span>
                </div>
                <div className="flex flex-col gap-gutter-xs">
                  {visiblePrompts.map((qp) => (
                    <button key={qp.label} type="button" onClick={() => sendMessage(qp.prompt)} title={qp.prompt} className="w-full text-left px-gutter-sm py-gutter-xs rounded bg-light-surface-container-low dark:bg-dark-surface-container border border-light-outline-variant dark:border-dark-outline-variant text-label-lg font-label text-light-on-surface dark:text-dark-on-surface hover:bg-light-surface-container dark:hover:bg-dark-surface-container-high transition-colors">{qp.label}</button>
                  ))}
                </div>
              </section>
            </aside>

            <main id="ofbiz-chat-main" className="lg:col-span-3 h-[75vh] lg:h-full min-h-0 rounded-md bg-light-surface-container-lowest dark:bg-dark-surface-container-low border border-light-outline-variant dark:border-dark-outline-variant flex flex-col overflow-hidden">
              <div className="shrink-0 px-gutter-lg py-gutter-md border-b border-light-outline-variant dark:border-dark-outline-variant flex flex-wrap items-center justify-between gap-gutter-sm">
                <div className="flex items-center gap-gutter-sm">
                  <span className="font-title text-title-md text-light-on-surface dark:text-dark-on-surface">OFBiz Assistant Session</span>
                  <span className="text-body-sm text-light-on-surface-variant dark:text-dark-on-surface-variant">Assistant API: {endpoints.chat} · OFBiz Assistant Session ({username}) · Plain-English replies · Structured results open in popup</span>
                </div>
                <div className="flex items-center gap-gutter-xs">
                  {muted && <span className="font-label text-label-md px-gutter-sm py-gutter-xs rounded-sm bg-light-error-container dark:bg-dark-error-container text-light-error dark:text-dark-error">Speaker muted</span>}
                  <span className="font-label text-label-md px-gutter-sm py-gutter-xs rounded-sm bg-light-surface-container dark:bg-dark-surface-container text-light-on-surface-variant dark:text-dark-on-surface-variant">Role: {role}</span>
                </div>
              </div>

              {dictation && (
                <div role="status" className="mx-gutter-lg mt-gutter-md rounded bg-light-surface-container-low dark:bg-dark-surface-container border border-light-outline-variant dark:border-dark-outline-variant px-gutter-md py-gutter-sm flex flex-wrap items-center justify-between gap-gutter-sm">
                  <span className="text-body-sm text-light-on-surface dark:text-dark-on-surface">Voice transcription: <strong>{dictation}</strong> — edit in the composer below and resend if needed.</span>
                  <div className="flex gap-2">
                    <button type="button" onClick={() => { setInput(dictation); composerRef.current?.focus?.(); }} className="px-gutter-sm py-gutter-xs rounded bg-light-primary dark:bg-dark-primary text-light-on-primary dark:text-dark-on-primary font-label text-label-md">Edit transcription</button>
                    <button type="button" onClick={() => setDictation('')} className="px-gutter-sm py-gutter-xs rounded bg-light-surface-container-lowest dark:bg-dark-surface-container-high border border-light-outline-variant dark:border-dark-outline-variant font-label text-label-md">Dismiss</button>
                  </div>
                </div>
              )}

              <div className="flex-1 min-h-0 p-gutter-lg flex flex-col gap-gutter-md overflow-y-auto ofbiz-chat-scroll">
                {messages.map((m, i) => (
                  <div key={i} className={m.role === 'user' ? 'ml-auto max-w-2xl rounded-md bg-light-secondary-container dark:bg-dark-secondary-container text-light-on-secondary-container dark:text-dark-on-secondary-container px-gutter-md py-gutter-sm flex flex-col gap-gutter-xs' : 'mr-auto max-w-2xl rounded-md bg-light-surface-container-low dark:bg-dark-surface-container border border-light-outline-variant dark:border-dark-outline-variant px-gutter-md py-gutter-md flex flex-col gap-gutter-sm'}>
                    <div className="flex flex-wrap items-center justify-between gap-gutter-md">
                      <span className={`font-label text-label-md ${m.role === 'assistant' ? 'text-light-primary dark:text-dark-primary' : ''}`}>{m.role === 'user' ? 'You' : 'OFBiz Assistant'}</span>
                      {m.role === 'user' && m.text && (
                        <button type="button" onClick={() => saveQueryAsTemplate(m.text)} className="font-label text-label-sm text-light-primary dark:text-dark-primary hover:underline">Save as template</button>
                      )}
                      {m.role === 'assistant' && m.audit && (
                        <span className="font-mono text-mono-sm text-light-on-surface-variant dark:text-dark-on-surface-variant tabular-nums">{m.audit.role} · {m.audit.domain} · {m.audit.latency_ms}ms · {m.audit.request_id}</span>
                      )}
                    </div>
                    <div className="whitespace-pre-wrap text-sm text-body-md text-pretty">{m.text}</div>
                    {m.dataFreshness?.state === 'stale' && <div className="text-label-sm text-light-warning dark:text-dark-warning">Stale / cached response — verify against live OFBiz when online.</div>}
                    {m.role === 'assistant' && m.text && !m.confirmation && (
                      <button type="button" onClick={() => readMessage(m.text, i)} className="inline-flex items-center gap-gutter-xs self-start px-gutter-sm py-gutter-xs rounded bg-light-surface-container-lowest dark:bg-dark-surface-container-high border border-light-outline-variant dark:border-dark-outline-variant text-light-on-surface dark:text-dark-on-surface font-label text-label-md hover:bg-light-surface-container">
                        <span className="material-symbols-outlined text-[16px] text-light-primary dark:text-dark-primary" aria-hidden="true">{speakingIndex === i ? 'stop_circle' : 'volume_up'}</span>
                        <span>{speakingIndex === i ? 'Stop reading' : 'Read aloud'}</span>
                      </button>
                    )}
                    {m.confirmation && <ConfirmationCard spec={m.confirmation} disabled={busy} onConfirm={() => resolveConfirmation(m.confirmation, 'confirm')} onDiscard={() => resolveConfirmation(m.confirmation, 'discard')} />}
                    {m.formSpec && !shouldOpenFormPopup(m.formSpec) && !m.structuredData && !m.confirmation && <SingleValueInline spec={m.formSpec} disabled={busy} onSubmit={(answer) => sendMessage(answer)} />}
                    {m.documentFields && Object.keys(m.documentFields).length > 0 && <div className="text-body-sm text-light-success dark:text-dark-success bg-green-50 dark:bg-green-900/20 border border-green-200 dark:border-green-800 rounded px-gutter-sm py-gutter-xs">Document fields extracted: {Object.keys(m.documentFields).length} field(s) applied to your query.</div>}
                    {m.ticket?.ticket_id && <div className="text-body-sm text-light-warning dark:text-dark-warning bg-amber-50 dark:bg-amber-900/20 border border-amber-200 dark:border-amber-800 rounded px-gutter-sm py-gutter-xs">Human handoff ticket {m.ticket.ticket_id} ({m.ticket.status}) — <button type="button" onClick={() => openHub('tickets')} className="underline">Open ticket queue</button></div>}
                    {(m.structuredData || m.formSpec) && (
                      <div className="flex flex-wrap gap-gutter-sm pt-gutter-xs">
                        {m.structuredData && <button type="button" onClick={() => setDataPopup(m.structuredData)} className="inline-flex items-center gap-gutter-xs px-gutter-sm py-gutter-xs rounded bg-light-surface-container-lowest dark:bg-dark-surface-container-high border border-light-outline-variant dark:border-dark-outline-variant text-light-primary dark:text-dark-primary font-label text-label-md hover:bg-light-surface-container"><span className="material-symbols-outlined text-[16px]" aria-hidden="true">table_view</span><span>View {m.structuredData.title} ({m.structuredData.count} records)</span></button>}
                        {m.formSpec && shouldOpenFormPopup(m.formSpec) && <button type="button" onClick={() => setFormPopup(m.formSpec)} className="inline-flex items-center gap-gutter-xs px-gutter-sm py-gutter-xs rounded bg-light-surface-container-lowest dark:bg-dark-surface-container-high border border-light-outline-variant dark:border-dark-outline-variant text-light-warning dark:text-dark-warning font-label text-label-md hover:bg-light-surface-container"><span className="material-symbols-outlined text-[16px]" aria-hidden="true">edit_note</span><span>Fill requested attributes</span></button>}
                      </div>
                    )}
                    {m.guardrails?.length > 0 && <div className="flex flex-wrap gap-1" aria-label="Visible safety guardrails">{m.guardrails.map((g, gi) => <span key={gi} className={`text-label-sm px-2 py-0.5 rounded border ${g.severity === 'warning' ? 'bg-amber-50 dark:bg-amber-900/20 border-amber-300 dark:border-amber-700 text-light-warning dark:text-dark-warning' : 'bg-light-surface-container dark:bg-dark-surface-container border-light-outline-variant dark:border-dark-outline-variant text-light-on-surface-variant dark:text-dark-on-surface-variant'}`}>{g.type}: {g.message}</span>)}</div>}
                    {m.route && <div className="text-body-sm text-light-primary dark:text-dark-primary break-all">Routed via Assistant → {m.route}</div>}
                    {m.tools && m.tools.length > 0 && (
                      <div className="space-y-2">
                        <div className="text-label-sm text-light-on-surface-variant dark:text-dark-on-surface-variant">Tool trace</div>
                        {m.tools.map((t, idx) => {
                          const name = t?.name || t?.tool || `tool_${idx}`;
                          const key = `${i}-${idx}`;
                          const open = expandedTool === key;
                          return (
                            <div key={key} className="border border-light-outline-variant dark:border-dark-outline-variant rounded bg-light-surface-container-lowest dark:bg-dark-surface-container">
                              <button type="button" onClick={() => setExpandedTool(open ? null : key)} className="w-full text-left px-gutter-sm py-gutter-xs text-label-md text-light-primary dark:text-dark-primary hover:bg-light-surface-container-low dark:hover:bg-dark-surface-container-high rounded">{name}</button>
                              {open && <div className="px-gutter-sm pb-gutter-sm text-xs text-light-on-surface-variant dark:text-dark-on-surface-variant space-y-2"><div className="font-medium text-light-on-surface dark:text-dark-on-surface">Skill Parameters</div><pre className="overflow-auto bg-light-surface-container dark:bg-dark-surface-container-high p-2 rounded">{JSON.stringify(t.input ?? t.args ?? {}, null, 2)}</pre><div className="font-medium text-light-on-surface dark:text-dark-on-surface">Result</div>{m.structuredData ? <p className="bg-light-surface-container dark:bg-dark-surface-container-high p-2 rounded">Structured records are shown in the Data Explorer popup.</p> : <pre className="overflow-auto bg-light-surface-container dark:bg-dark-surface-container-high p-2 rounded">{JSON.stringify(t.output ?? t.result ?? {}, null, 2)}</pre>}</div>}
                            </div>
                          );
                        })}
                      </div>
                    )}
                    {m.audit && (
                      <details className="text-body-sm text-light-on-surface-variant dark:text-dark-on-surface-variant">
                        <summary className="cursor-pointer text-light-primary dark:text-dark-primary hover:underline">Audit trail & citations</summary>
                        <div className="mt-2 rounded bg-light-surface-container dark:bg-dark-surface-container-high border border-light-outline-variant dark:border-dark-outline-variant p-2 space-y-1">
                          <div>Request: {m.audit.request_id} · {m.audit.timestamp} · role {m.audit.role} · routed to {m.audit.routed_to}</div>
                          <div>Services: {m.audit.services?.length ? m.audit.services.join(', ') : 'none recorded'}</div>
                          <div>Entities: {m.audit.entities?.length ? m.audit.entities.join(', ') : 'none recorded'}</div>
                          <div>Evidence: {m.audit.evidence?.length ? m.audit.evidence.join(', ') : 'none recorded'}</div>
                          {m.audit.attachments?.length > 0 && <div>Attachments: {m.audit.attachments.map((a) => a.name).join(', ')}</div>}
                          <button type="button" onClick={() => runCommand('lineage_explain', { action_id: m.auditId }, { displayReply: true })} className="px-2 py-0.5 rounded border border-light-outline-variant dark:border-dark-outline-variant text-light-primary dark:text-dark-primary">Explain data lineage</button>
                        </div>
                      </details>
                    )}
                    {m.lineage && (
                      <details className="text-body-sm text-light-on-surface-variant dark:text-dark-on-surface-variant">
                        <summary className="cursor-pointer text-light-primary dark:text-dark-primary hover:underline">Data lineage & explainability</summary>
                        <ol className="mt-2 list-decimal list-inside space-y-1 rounded bg-light-surface-container dark:bg-dark-surface-container-high border border-light-outline-variant dark:border-dark-outline-variant p-2">
                          {(m.lineage.steps || []).map((s, si) => <li key={si}><strong>{s.stage}:</strong> {s.detail}</li>)}
                        </ol>
                        <div className="mt-1">Redaction: {m.lineage.redaction_level} · IDs: {(m.lineage.record_ids || []).slice(0, 8).join(', ') || 'none'}</div>
                      </details>
                    )}
                    {m.role === 'assistant' && m.text && !m.confirmation && (
                      <div className="flex items-center gap-gutter-xs pt-gutter-xs border-t border-light-outline-variant dark:border-dark-outline-variant">
                        <span className="font-label text-label-sm text-light-on-surface-variant dark:text-dark-on-surface-variant">Helpful?</span>
                        <button type="button" onClick={() => sendFeedback('up')} className="px-gutter-sm py-gutter-xs rounded-sm border border-light-outline-variant dark:border-dark-outline-variant text-label-sm font-label text-light-on-surface dark:text-dark-on-surface hover:bg-light-surface-container">Yes</button>
                        <button type="button" onClick={() => sendFeedback('down')} className="px-gutter-sm py-gutter-xs rounded-sm border border-light-outline-variant dark:border-dark-outline-variant text-label-sm font-label text-light-on-surface dark:text-dark-on-surface hover:bg-light-surface-container">No</button>
                      </div>
                    )}
                  </div>
                ))}
                {busy && <div className="text-body-sm text-light-on-surface-variant dark:text-dark-on-surface-variant italic">Consulting OFBiz Assistant...</div>}
                <div ref={bottomRef} />
              </div>

              {suggestions.length > 0 && !offline && (
                <div className="shrink-0 px-gutter-lg py-gutter-sm border-t border-light-outline-variant dark:border-dark-outline-variant bg-light-surface-container-low dark:bg-dark-surface-container flex flex-wrap items-center gap-gutter-sm">
                  <span className="font-label text-label-md text-light-on-surface-variant dark:text-dark-on-surface-variant">Suggested follow-ups:</span>
                  {suggestions.slice(0, 4).map((s, si) => <button key={`${s}-${si}`} type="button" onClick={() => sendMessage(s)} className="px-gutter-sm py-gutter-xs rounded bg-light-surface-container-lowest dark:bg-dark-surface-container-high border border-light-outline-variant dark:border-dark-outline-variant text-label-md font-label text-light-primary dark:text-dark-primary hover:bg-light-surface-container">{s.slice(0, 64)}</button>)}
                </div>
              )}

              <form onSubmit={(e) => { e.preventDefault(); sendMessage(); }} className="shrink-0 p-gutter-md border-t border-light-outline-variant dark:border-dark-outline-variant flex items-end gap-gutter-sm relative">
                <div className="flex-1 relative">
                  <input ref={composerRef} value={input} onChange={(e) => setInput(e.target.value)} placeholder="Ask OFBiz assistant..." aria-label="Ask OFBiz assistant" aria-autocomplete="list" aria-expanded={completionSuggestions.length > 0} className="w-full rounded bg-light-surface-container-lowest dark:bg-dark-surface-container border border-light-outline dark:border-dark-outline text-light-on-surface dark:text-dark-on-surface text-body-md px-gutter-md py-gutter-sm placeholder:text-light-on-surface-variant dark:placeholder:text-dark-on-surface-variant focus:outline-none focus:border-light-primary focus:ring-2 focus:ring-light-primary/20" />
                  {completionSuggestions.length > 0 && (
                    <div role="listbox" aria-label="Completion suggestions" className="absolute bottom-full left-0 right-0 mb-1 rounded-lg bg-light-surface-container-lowest dark:bg-dark-surface-container-low border border-light-outline-variant dark:border-dark-outline-variant shadow-lg z-20">
                      {completionSuggestions.map((s, si) => <button key={`${s}-${si}`} type="button" role="option" aria-selected={false} onClick={() => { setInput(s); composerRef.current?.focus?.(); }} className="block w-full text-left px-gutter-md py-gutter-sm text-body-sm text-light-on-surface dark:text-dark-on-surface hover:bg-light-surface-container dark:hover:bg-dark-surface-container-high">{s}</button>)}
                    </div>
                  )}
                </div>
                <button type="submit" disabled={busy || !input.trim()} aria-label="Send" className="inline-flex items-center justify-center gap-gutter-xs px-gutter-md py-gutter-sm rounded bg-light-primary dark:bg-dark-primary text-light-on-primary dark:text-dark-on-primary font-label text-label-lg transition-colors hover:bg-light-primary-container disabled:opacity-50">
                  <span>Send</span>
                  <span className="material-symbols-outlined text-[18px]" aria-hidden="true">send</span>
                </button>
              </form>
            </main>
          </div>
        </div>
      </div>

      {inspectorOpen && (
        <div className="fixed inset-0 bg-black/60 flex items-center justify-center p-4 z-50" role="dialog" aria-modal="true" aria-label="FastAPI HTTP Payload Inspector">
          <div className="w-full max-w-3xl bg-light-surface-container-lowest dark:bg-dark-surface-container-low border border-light-outline-variant dark:border-dark-outline-variant rounded-xl p-6 space-y-4 max-h-[85vh] overflow-auto">
            <div className="flex items-center justify-between">
              <h2 className="font-headline text-headline-sm text-light-on-surface dark:text-dark-on-surface">FastAPI HTTP Payload Inspector</h2>
              <button type="button" onClick={() => setInspectorOpen(false)} className="px-3 py-2 rounded bg-light-surface-container-low dark:bg-dark-surface-container border border-light-outline-variant dark:border-dark-outline-variant">Close Inspector</button>
            </div>
            <div><h3 className="text-label-md text-light-on-surface-variant dark:text-dark-on-surface-variant mb-2">Request Headers</h3><pre className="text-xs bg-light-surface-container dark:bg-dark-surface-container-high border border-light-outline-variant dark:border-dark-outline-variant rounded p-3 overflow-auto">{JSON.stringify(payloadPreview.headers, null, 2)}</pre></div>
            <div><h3 className="text-label-md text-light-on-surface-variant dark:text-dark-on-surface-variant mb-2">Active JSON Payload Body</h3><pre className="text-xs bg-light-surface-container dark:bg-dark-surface-container-high border border-light-outline-variant dark:border-dark-outline-variant rounded p-3 overflow-auto">{JSON.stringify(payloadPreview.body, null, 2)}</pre></div>
            <div className="text-xs text-light-on-surface-variant dark:text-dark-on-surface-variant">Endpoint: {payloadPreview.url}</div>
          </div>
        </div>
      )}

      {enterpriseOpen && (
        <EnterprisePanel
          initialTab={enterpriseTab}
          alerts={alerts}
          tickets={tickets}
          analytics={analytics}
          templates={templates}
          capabilities={capabilities}
          role={role}
          onClose={() => setEnterpriseOpen(false)}
          onRefreshAlerts={loadAlerts}
          onRefreshTickets={loadTickets}
          onRefreshAnalytics={loadAnalytics}
          onTicketAction={async (ticketId, status) => {
            const data = await runCommand('ticket_update', { action_id: ticketId, user_decision: status });
            if (data) setNotice(`Ticket ${ticketId} updated to ${status}.`);
            loadTickets();
          }}
          onRunTemplate={runTemplate}
          onDeleteTemplate={(id) => updateTemplates(templates.filter((t) => t.id !== id))}
          onAddTemplate={addTemplate}
          onCommand={(command, extra) => runCommand(command, extra, { displayReply: ['lineage_explain', 'kpi_report', 'comparison', 'anomaly_scan', 'bulk_preview', 'bulk_execute', 'delegate', 'feedback', 'escalate', 'accessibility_profile', 'language'].includes(command) })}
          onOpenData={(dataset) => setDataPopup(dataset)}
        />
      )}

      {dataPopup && (
        <StructuredDataPopup
          dataset={dataPopup}
          onClose={() => setDataPopup(null)}
          onGovernedExport={governedExport}
          onDrillDown={drillDown}
        />
      )}
      {formPopup && (
        <AttributeFormPopup
          spec={formPopup}
          onClose={() => setFormPopup(null)}
          onSubmit={(answer) => { setFormPopup(null); sendMessage(answer); }}
        />
      )}
    </div>
  );
}

function sinceString(iso) {
  if (!iso) return '';
  const at = String(iso).slice(11, 19);
  return ` since ${at} UTC`;
}

export { QUICK_PROMPTS };






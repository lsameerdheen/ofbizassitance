import React, { useEffect, useMemo, useRef, useState } from 'react';

const AGENT_DOMAINS = {
  orders: { label: 'Orders', port: 8087 },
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
};

const QUICK_PROMPTS_BY_DOMAIN = {
  orders: [
    { label: 'Check Inventory', prompt: 'Check inventory levels and availability', icon: 'inventory' },
    { label: 'Create Sales Order', prompt: 'Create a new sales order', icon: 'order' },
    { label: 'Invoice Status', prompt: 'Check invoice status', icon: 'invoice' },
    { label: 'Customer Credit', prompt: 'Check customer credit balance', icon: 'credit' },
  ],
  accounting: [
    { label: 'Invoice Status', prompt: 'Check invoice status', icon: 'invoice' },
    { label: 'Apply Payment', prompt: 'Apply payment to invoice', icon: 'payment' },
    { label: 'GL Balance', prompt: 'Check general ledger balance', icon: 'balance' },
    { label: 'Close Period', prompt: 'Close accounting period', icon: 'close' },
  ],
  shipment: [
    { label: 'Create Shipment', prompt: 'Create a new shipment', icon: 'shipment' },
    { label: 'Create Package', prompt: 'Create a new package', icon: 'package' },
    { label: 'Confirm Delivery', prompt: 'Confirm delivery of shipment', icon: 'delivery' },
    { label: 'Close Shipment', prompt: 'Close the shipment', icon: 'close' },
    { label: 'Archive Shipment', prompt: 'Archive the shipment', icon: 'archive' },
  ],
  facility_inventory: [
    { label: 'Create Facility', prompt: 'Create a new warehouse facility', icon: 'facility' },
    { label: 'Transfer Stock', prompt: 'Transfer stock between facilities', icon: 'transfer' },
    { label: 'Physical Inventory', prompt: 'Start a physical inventory count', icon: 'inventory' },
    { label: 'Close Facility Audit', prompt: 'Close the facility audit', icon: 'close' },
  ],
  party: [
    { label: 'Create Party', prompt: 'Create a new person or organisation party', icon: 'party' },
    { label: 'Add Contact', prompt: 'Add an email, phone or address to a party', icon: 'contact' },
    { label: 'Onboard Vendor', prompt: 'Onboard a party as a supplier', icon: 'vendor' },
    { label: 'Deactivate Party', prompt: 'Deactivate a party', icon: 'close' },
  ],
  product: [
    { label: 'Create Product', prompt: 'Create a new product with its attributes', icon: 'product' },
    { label: 'Set Price', prompt: 'Create a new price for a product', icon: 'price' },
    { label: 'Map Supplier', prompt: 'Map a supplier to a product', icon: 'supplier' },
    { label: 'Discontinue Product', prompt: 'Discontinue a product', icon: 'close' },
  ],
  marketing: [
    { label: 'Create Campaign', prompt: 'Create a new marketing campaign', icon: 'campaign' },
    { label: 'Build Contact List', prompt: 'Create a contact list and add a consented party', icon: 'segment' },
    { label: 'New Opportunity', prompt: 'Create a new sales opportunity', icon: 'opportunity' },
    { label: 'Close Campaign', prompt: 'Close a marketing campaign', icon: 'close' },
  ],
  humanres: [
    { label: 'Create Employment', prompt: 'Create a new employment for an employee', icon: 'party' },
    { label: 'Performance Review', prompt: 'Create a performance review for an employee', icon: 'document' },
    { label: 'Request Leave', prompt: 'Create a leave request for an employee', icon: 'calendar' },
    { label: 'Terminate Employment', prompt: 'Terminate an employment with a termination type and reason', icon: 'close' },
  ],
  content: [
    { label: 'Create Content', prompt: 'Create a new content record', icon: 'document' },
    { label: 'Create Web Page', prompt: 'Create a web page for a web site', icon: 'page' },
    { label: 'Create Survey', prompt: 'Create a new survey with a question', icon: 'survey' },
    { label: 'Archive Content', prompt: 'Archive a content record', icon: 'archive' },
  ],
  security: [
    { label: 'Create User Login', prompt: 'Create a new user login for a party', icon: 'party' },
    { label: 'Assign Security Group', prompt: 'Assign a user login to a security group', icon: 'security' },
    { label: 'Audit Login History', prompt: 'Audit the login history for the last 30 days', icon: 'audit' },
    { label: 'Deactivate Login', prompt: 'Deactivate a user login', icon: 'close' },
  ],
  workeffort: [
    { label: 'Create Work Effort', prompt: 'Create a new work effort for a project', icon: 'order' },
    { label: 'Assign Work Effort', prompt: 'Assign a party to a work effort', icon: 'party' },
    { label: 'Log Time', prompt: 'Log time against a work effort', icon: 'calendar' },
    { label: 'Close Work Effort', prompt: 'Close a work effort', icon: 'close' },
  ],
  other: [
    { label: 'Create UOM', prompt: 'Create a new unit of measure', icon: 'product' },
    { label: 'Add Note', prompt: 'Add a note to a party record', icon: 'document' },
    { label: 'Look Up Records', prompt: 'Search the Party table for a party by ID', icon: 'search' },
    { label: 'Archive Record', prompt: 'Archive an enumeration record', icon: 'archive' },
  ],
};

// Runtime config is injected by the container entrypoint as /config.js.
// In local dev (no /config.js) the defaults preserve the original localhost ports.
const RUNTIME_CONFIG = typeof window !== 'undefined' ? (window.__OFBIZ_CONFIG__ || {}) : {};

function agentBaseFor(domain) {
  const override = RUNTIME_CONFIG.agents?.[domain];
  if (override) return String(override).replace(/\/+$/, '');
  const template = RUNTIME_CONFIG.agentUrlTemplate || 'http://localhost:{port}';
  const port = AGENT_DOMAINS[domain]?.port ?? 8089;
  return String(template)
    .replaceAll('{port}', String(port))
    .replaceAll('{domain-slug}', domain.replaceAll('_', '-'))
    .replaceAll('{domain}', domain)
    .replace(/\/+$/, '');
}

function endpointsFor(domain) {
  const base = agentBaseFor(domain);
  return { auth: `${base}/auth`, refresh: `${base}/refresh`, chat: `${base}/chat` };
}

function makeSessionId() {
  return `sess_ofbiz_${Math.random().toString(36).slice(2, 10)}`;
}

function mockReplyFor(text) {
  const t = (text || '').toLowerCase();
  if (t.includes('inventory') || t.includes('stock')) {
    return {
      text: 'Inventory check complete: SKU-9988 has 450 units available at WH-MAIN.',
      tools: [{ name: 'ofbiz_order_o2c.check_inventory', input: { sku: 'SKU-9988', facilityId: 'WH-MAIN' }, output: { sku: 'SKU-9988', available_qty: 450, reserved_qty: 20 } }],
    };
  }
  if (t.includes('invoice')) {
    return {
      text: 'Invoice INV-2024-8849 is INVOICE_PAID. Outstanding amount is 0.00 USD.',
      tools: [{ name: 'ofbiz_order_o2c.get_invoice_status', input: { invoiceId: 'INV-2024-8849' }, output: { invoiceId: 'INV-2024-8849', statusId: 'INVOICE_PAID', total: 1200.0 } }],
    };
  }
  if (t.includes('order')) {
    return {
      text: 'Sales order SO-10045 created for customer C1002.',
      tools: [{ name: 'ofbiz_order_o2c.create_sales_order', input: { partyId: 'C1002' }, output: { orderId: 'SO-10045', status: 'ORDER_CREATED' } }],
    };
  }
  return { text: `I can help with that. (Mock response for: ${text})`, tools: [{ name: 'ofbiz_agent.mock', input: { message: text }, output: { ok: true } }] };
}

export default function ChatApp() {
  const [view, setView] = useState('login');
  const [configOpen, setConfigOpen] = useState(false);
  const [inspectorOpen, setInspectorOpen] = useState(false);
  const [domain, setDomain] = useState('orders');
  const [endpoints, setEndpoints] = useState(endpointsFor('orders'));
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
  const bottomRef = useRef(null);

  useEffect(() => { setEndpoints(endpointsFor(domain)); }, [domain]);
  useEffect(() => { bottomRef.current?.scrollIntoView?.({ behavior: 'smooth' }); }, [messages, busy]);

  const quickPrompts = QUICK_PROMPTS_BY_DOMAIN[domain] || QUICK_PROMPTS_BY_DOMAIN.orders;
  const payloadPreview = useMemo(() => ({
    url: endpoints.chat,
    method: 'POST',
    headers: { 'Content-Type': 'application/json', ofbiztoken: token || '<token>', authendicated: token ? 'true' : 'false', refreshtoken: refreshToken || '<refresh>' },
    body: { user_id: username || 'admin', message: input || '<message>', session_id: sessionId || '<session>' },
  }), [endpoints.chat, token, refreshToken, username, input, sessionId]);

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
      setMessages([{ role: 'assistant', text: `Welcome back, ${username}. Mock Demo Mode is active. Session ${sid} is ready.` }]);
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
      setMessages([{ role: 'assistant', text: `Welcome back, ${username}. Session ${sid} is ready.` }]);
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
    setView('login'); setMessages([]); setInput(''); setToken(''); setRefreshToken(''); setSessionId(''); setError(''); setExpandedTool(null);
  }

  async function sendMessage(text) {
    const msg = (text ?? input).trim();
    if (!msg || busy) return;
    setInput(''); setError('');
    setMessages((m) => [...m, { role: 'user', text: msg }]);
    setBusy(true);
    try {
      if (useMock) {
        await new Promise((r) => setTimeout(r, 1200));
        const reply = mockReplyFor(msg);
        setMessages((m) => [...m, { role: 'assistant', text: reply.text, tools: reply.tools }]);
      } else {
        const res = await fetch(endpoints.chat, {
          method: 'POST',
          headers: { 'Content-Type': 'application/json', ofbiztoken: token, authendicated: 'true', refreshtoken: refreshToken },
          body: JSON.stringify({ user_id: username, message: msg, session_id: sessionId }),
        });
        if (!res.ok) {
          const detail = await res.text().catch(() => '');
          setMessages((m) => [...m, { role: 'assistant', text: `API Request Failed (${res.status}): ${detail || res.statusText}` }]);
        } else {
          const data = await res.json();
          const textReply = data?.response ?? data?.reply ?? data?.message ?? JSON.stringify(data);
          setMessages((m) => [...m, { role: 'assistant', text: typeof textReply === 'string' ? textReply : JSON.stringify(textReply), tools: data?.tools_used || [] }]);
        }
      }
    } catch (err) {
      setMessages((m) => [...m, { role: 'assistant', text: `API Request Failed: ${err?.message || err}` }]);
    } finally {
      setBusy(false);
    }
  }

  if (view === 'login') {
    return (
      <div className="min-h-screen bg-slate-950 text-slate-100 flex items-center justify-center p-6">
        <div className="w-full max-w-xl bg-slate-900 border border-slate-800 rounded-2xl p-8 shadow-xl">
          <div className="flex items-center justify-between mb-6">
            <div>
              <p className="text-xs uppercase tracking-widest text-sky-400">OFBiz Agent</p>
              <h1 className="text-2xl font-bold mt-1">OFBiz AI Agent Portal</h1>
              <p className="text-sm text-slate-400 mt-1">Sign in to start an authenticated agent session.</p>
            </div>
            <button type="button" onClick={() => setConfigOpen(true)} className="px-3 py-2 text-sm rounded-lg bg-slate-800 hover:bg-slate-700 border border-slate-700">API Config</button>
          </div>
          <div className="text-xs text-slate-400 mb-4 space-y-1">
            <div>Auth: <span className="text-slate-200">{endpoints.auth}</span></div>
            <div>Chat: <span className="text-slate-200">{endpoints.chat}</span></div>
          </div>
          {error && <div className="mb-4 rounded-lg border border-red-500/40 bg-red-500/10 px-3 py-2 text-sm text-red-200">{error}</div>}
          <form onSubmit={handleLogin} className="space-y-4">
            <label className="block">
              <span className="text-sm text-slate-300">Username</span>
              <input value={username} onChange={(e) => setUsername(e.target.value)} placeholder="e.g., admin" className="mt-1 w-full rounded-lg bg-slate-950 border border-slate-700 px-3 py-2 outline-none focus:border-sky-500" />
            </label>
            <label className="block">
              <span className="text-sm text-slate-300">Password</span>
              <input type="password" value={password} onChange={(e) => setPassword(e.target.value)} placeholder="Enter OFBiz password" className="mt-1 w-full rounded-lg bg-slate-950 border border-slate-700 px-3 py-2 outline-none focus:border-sky-500" />
            </label>
            <button type="submit" disabled={busy} className="w-full rounded-lg bg-sky-600 hover:bg-sky-500 disabled:opacity-60 px-4 py-2 font-medium">
              {busy ? 'Connecting...' : 'Start Authendicated Session'}
            </button>
          </form>
          <p className="mt-4 text-xs text-slate-500">Use API Config to change endpoints or enable mock mode before login.</p>
        </div>
        {configOpen && (
          <div className="fixed inset-0 bg-black/60 flex items-center justify-center p-4 z-50">
            <div className="w-full max-w-lg bg-slate-900 border border-slate-700 rounded-xl p-6 space-y-4">
              <div className="flex items-center justify-between">
                <h2 className="text-lg font-semibold">Pre-Login Endpoint Configuration</h2>
                <button type="button" onClick={() => setConfigOpen(false)} className="text-slate-400 hover:text-white">Close</button>
              </div>
              <label className="block">
                <span className="text-sm text-slate-300">Agent Domain</span>
                <select aria-label="Agent Domain" value={domain} onChange={(e) => setDomain(e.target.value)} className="mt-1 w-full rounded-lg bg-slate-950 border border-slate-700 px-3 py-2">
                  {Object.entries(AGENT_DOMAINS).map(([key, v]) => <option key={key} value={key}>{v.label}</option>)}
                </select>
              </label>
              <label className="block"><span className="text-sm text-slate-300">Auth Endpoint</span><input value={endpoints.auth} onChange={(e) => setEndpoints({ ...endpoints, auth: e.target.value })} className="mt-1 w-full rounded-lg bg-slate-950 border border-slate-700 px-3 py-2" /></label>
              <label className="block"><span className="text-sm text-slate-300">Refresh Endpoint</span><input value={endpoints.refresh} onChange={(e) => setEndpoints({ ...endpoints, refresh: e.target.value })} className="mt-1 w-full rounded-lg bg-slate-950 border border-slate-700 px-3 py-2" /></label>
              <label className="block"><span className="text-sm text-slate-300">Chat Endpoint</span><input value={endpoints.chat} onChange={(e) => setEndpoints({ ...endpoints, chat: e.target.value })} className="mt-1 w-full rounded-lg bg-slate-950 border border-slate-700 px-3 py-2" /></label>
              <label className="flex items-center gap-2 text-sm text-slate-300">
                <input type="checkbox" checked={useMock} onChange={(e) => setUseMock(e.target.checked)} />
                Use Interactive Mock Mode
              </label>
              {(RUNTIME_CONFIG.mcpServerUrl || RUNTIME_CONFIG.knowledgeMcpUrl || RUNTIME_CONFIG.litellmProxyUrl) && (
                <div className="rounded-lg border border-slate-700 bg-slate-950 p-3 text-xs text-slate-400 space-y-1">
                  <div className="text-slate-300 font-medium mb-1">Deployed Services</div>
                  {RUNTIME_CONFIG.mcpServerUrl && <div>MCP Server: <span className="text-slate-200">{RUNTIME_CONFIG.mcpServerUrl}</span></div>}
                  {RUNTIME_CONFIG.knowledgeMcpUrl && <div>Knowledge MCP: <span className="text-slate-200">{RUNTIME_CONFIG.knowledgeMcpUrl}</span></div>}
                  {RUNTIME_CONFIG.litellmProxyUrl && <div>LiteLLM Proxy: <span className="text-slate-200">{RUNTIME_CONFIG.litellmProxyUrl}</span></div>}
                  {RUNTIME_CONFIG.litellmModel && <div>Super Agent Model: <span className="text-slate-200">{RUNTIME_CONFIG.litellmModel}</span></div>}
                </div>
              )}
              <div className="flex justify-end"><button type="button" onClick={() => setConfigOpen(false)} className="px-4 py-2 rounded-lg bg-sky-600 hover:bg-sky-500">Done</button></div>
            </div>
          </div>
        )}
      </div>
    );
  }

  return (
    <div className="min-h-screen bg-slate-950 text-slate-100">
      <div className="max-w-6xl mx-auto p-4 md:p-6">
        <header className="flex flex-wrap items-center justify-between gap-3 border-b border-slate-800 pb-4 mb-4">
          <div>
            <p className="text-xs uppercase tracking-widest text-sky-400">OFBiz Agent Portal</p>
            <h1 className="text-xl font-semibold">Session: {sessionId}</h1>
            <p className="text-sm text-slate-400">FastAPI: {endpoints.chat}</p>
          </div>
          <div className="flex items-center gap-2">
            <span className="text-sm px-2 py-1 rounded bg-slate-800 border border-slate-700">{username}</span>
            {useMock && <span className="text-xs px-2 py-1 rounded bg-amber-500/20 text-amber-200 border border-amber-500/30">Mock Demo Mode</span>}
            <button type="button" onClick={() => setInspectorOpen(true)} className="px-3 py-2 text-sm rounded-lg bg-slate-800 hover:bg-slate-700 border border-slate-700">Inspect Payload</button>
            <button type="button" onClick={() => { setMessages([{ role: 'assistant', text: 'Conversation cleared.' }]); setExpandedTool(null); }} title="Clear Chat History" className="px-3 py-2 text-sm rounded-lg bg-slate-800 hover:bg-slate-700 border border-slate-700">Clear</button>
            <button type="button" onClick={handleSignOut} title="Sign Out" className="px-3 py-2 text-sm rounded-lg bg-red-600/80 hover:bg-red-500">Sign Out</button>
          </div>
        </header>

        <div className="grid grid-cols-1 lg:grid-cols-4 gap-4">
          <aside className="lg:col-span-1 space-y-3">
            <div className="bg-slate-900 border border-slate-800 rounded-xl p-4">
              <h2 className="font-medium mb-2">Session Info</h2>
              <div className="text-sm text-slate-300 space-y-1">
                <div>User: <span className="text-slate-100">{username}</span></div>
                <div>Domain: <span className="text-slate-100">{AGENT_DOMAINS[domain]?.label}</span></div>
                <div>Mode: <span className="text-slate-100">{useMock ? 'Mock OFBiz token' : 'Live token'}</span></div>
                <div className="break-all text-xs text-slate-400">{useMock ? 'Mock OFBiz token active' : `Token: ${token ? token.slice(0, 18) + '...' : 'none'}`}</div>
              </div>
            </div>
            <div className="bg-slate-900 border border-slate-800 rounded-xl p-4">
              <h2 className="font-medium mb-2">Quick Prompts</h2>
              <div className="flex flex-col gap-2">
                {quickPrompts.map((qp) => (
                  <button key={qp.label} type="button" onClick={() => sendMessage(qp.prompt)} className="text-left text-sm px-3 py-2 rounded-lg bg-slate-800 hover:bg-slate-700 border border-slate-700">{qp.label}</button>
                ))}
              </div>
            </div>
          </aside>

          <main className="lg:col-span-3 bg-slate-900 border border-slate-800 rounded-xl flex flex-col min-h-[70vh]">
            <div className="p-4 border-b border-slate-800"><div className="text-sm text-slate-400">OFBiz Session ({username})</div></div>
            <div className="flex-1 overflow-auto p-4 space-y-4">
              {messages.map((m, i) => (
                <div key={i} className={`rounded-lg px-4 py-3 ${m.role === 'user' ? 'bg-sky-600/20 border border-sky-500/30 ml-8' : 'bg-slate-800/80 border border-slate-700 mr-8'}`}>
                  <div className="text-xs uppercase tracking-wide text-slate-400 mb-1">{m.role === 'user' ? 'You' : 'Agent'}</div>
                  <div className="whitespace-pre-wrap text-sm">{m.text}</div>
                  {m.tools && m.tools.length > 0 && (
                    <div className="mt-3 space-y-2">
                      <div className="text-xs text-slate-400">Tool trace</div>
                      {m.tools.map((t, idx) => {
                        const name = t?.name || t?.tool || `tool_${idx}`;
                        const key = `${i}-${idx}`;
                        const open = expandedTool === key;
                        return (
                          <div key={key} className="border border-slate-700 rounded bg-slate-950/50">
                            <button type="button" onClick={() => setExpandedTool(open ? null : key)} className="w-full text-left px-3 py-2 text-xs text-sky-300 hover:bg-slate-800 rounded">{name}</button>
                            {open && (
                              <div className="px-3 pb-3 text-xs text-slate-300 space-y-2">
                                <div className="font-medium text-slate-200">Skill Parameters</div>
                                <pre className="overflow-auto bg-slate-900 p-2 rounded">{JSON.stringify(t.input ?? t.args ?? {}, null, 2)}</pre>
                                <div className="font-medium text-slate-200">Result</div>
                                <pre className="overflow-auto bg-slate-900 p-2 rounded">{JSON.stringify(t.output ?? t.result ?? {}, null, 2)}</pre>
                              </div>
                            )}
                          </div>
                        );
                      })}
                    </div>
                  )}
                </div>
              ))}
              {busy && <div className="text-sm text-slate-400 italic">Consulting {AGENT_DOMAINS[domain]?.label || 'OFBiz'} skills...</div>}
              <div ref={bottomRef} />
            </div>
            <form onSubmit={(e) => { e.preventDefault(); sendMessage(); }} className="p-4 border-t border-slate-800 flex gap-2">
              <input value={input} onChange={(e) => setInput(e.target.value)} placeholder="Ask OFBiz agent..." className="flex-1 rounded-lg bg-slate-950 border border-slate-700 px-3 py-2 outline-none focus:border-sky-500" />
              <button type="submit" disabled={busy || !input.trim()} className="px-4 py-2 rounded-lg bg-sky-600 hover:bg-sky-500 disabled:opacity-50">Send</button>
            </form>
          </main>
        </div>
      </div>

      {inspectorOpen && (
        <div className="fixed inset-0 bg-black/60 flex items-center justify-center p-4 z-50">
          <div className="w-full max-w-3xl bg-slate-900 border border-slate-700 rounded-xl p-6 space-y-4 max-h-[85vh] overflow-auto">
            <div className="flex items-center justify-between">
              <h2 className="text-lg font-semibold">FastAPI HTTP Payload Inspector</h2>
              <button type="button" onClick={() => setInspectorOpen(false)} className="px-3 py-2 rounded bg-slate-800 hover:bg-slate-700">Close Inspector</button>
            </div>
            <div>
              <h3 className="text-sm font-medium text-slate-300 mb-2">Request Headers</h3>
              <pre className="text-xs bg-slate-950 border border-slate-800 rounded p-3 overflow-auto">{JSON.stringify(payloadPreview.headers, null, 2)}</pre>
            </div>
            <div>
              <h3 className="text-sm font-medium text-slate-300 mb-2">Active JSON Payload Body</h3>
              <pre className="text-xs bg-slate-950 border border-slate-800 rounded p-3 overflow-auto">{JSON.stringify(payloadPreview.body, null, 2)}</pre>
            </div>
            <div className="text-xs text-slate-400">Endpoint: {payloadPreview.url}</div>
          </div>
        </div>
      )}
    </div>
  );
}

export { AGENT_DOMAINS, QUICK_PROMPTS_BY_DOMAIN };

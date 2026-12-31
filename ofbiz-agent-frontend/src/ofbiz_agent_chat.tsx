import React, { useEffect, useMemo, useRef, useState } from 'react';

const QUICK_PROMPTS = [
  { label: 'Shipment Delay', prompt: 'What is the shipment delay status for order #10024? If delayed, should we cancel?', icon: 'shipment' },
  { label: 'Pending AR', prompt: 'Show pending accounts receivable invoices', icon: 'invoice' },
  { label: 'Inventory Check', prompt: 'Check inventory reservations and possible backorders', icon: 'inventory' },
  { label: 'Create Order', prompt: 'Create a new sales order for a customer', icon: 'order' },
];

// Runtime config is injected by the container entrypoint as /config.js.
// In local dev (no /config.js) the defaults preserve the original localhost port.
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
  const [view, setView] = useState('login');
  const [configOpen, setConfigOpen] = useState(false);
  const [inspectorOpen, setInspectorOpen] = useState(false);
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
  const bottomRef = useRef(null);

  useEffect(() => { bottomRef.current?.scrollIntoView?.({ behavior: 'smooth' }); }, [messages, busy]);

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
          let textReply = data?.response ?? data?.reply ?? data?.message ?? JSON.stringify(data);
          if (typeof textReply === 'string' && textReply.trim().startsWith('{')) {
            try {
              const nested = JSON.parse(textReply);
              if (typeof nested?.reply === 'string') textReply = nested.reply;
            } catch {}
          }
          const route = data?.result?.routed_to || data?.result?.routed_domain || data?.result?.domain || '';
          setMessages((m) => [...m, { role: 'assistant', text: typeof textReply === 'string' ? textReply : JSON.stringify(textReply), route, tools: data?.tools_used || [] }]);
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
              <p className="text-xs uppercase tracking-widest text-sky-400">OFBiz Assistant</p>
              <h1 className="text-2xl font-bold mt-1">OFBiz AI Agent Portal</h1>
              <p className="text-sm text-slate-400 mt-1">Sign in to start an authenticated assistant session.</p>
            </div>
            <button type="button" onClick={() => setConfigOpen(true)} className="px-3 py-2 text-sm rounded-lg bg-slate-800 hover:bg-slate-700 border border-slate-700">API Config</button>
          </div>
          <div className="text-xs text-slate-400 mb-4 space-y-1">
            <div>Assistant: <span className="text-slate-200">{assistantBase()}</span></div>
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
          <p className="mt-4 text-xs text-slate-500">Use API Config to change the assistant endpoint or enable mock mode before login.</p>
        </div>
        {configOpen && (
          <div className="fixed inset-0 bg-black/60 flex items-center justify-center p-4 z-50">
            <div className="w-full max-w-lg bg-slate-900 border border-slate-700 rounded-xl p-6 space-y-4">
              <div className="flex items-center justify-between">
                <h2 className="text-lg font-semibold">Pre-Login Endpoint Configuration</h2>
                <button type="button" onClick={() => setConfigOpen(false)} className="text-slate-400 hover:text-white">Close</button>
              </div>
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
            <p className="text-xs uppercase tracking-widest text-sky-400">OFBiz Assistant Portal</p>
            <h1 className="text-xl font-semibold">Session: {sessionId}</h1>
            <p className="text-sm text-slate-400">Assistant API: {endpoints.chat}</p>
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
                <div>Service: <span className="text-slate-100">OFBiz Assistant (routes all domains)</span></div>
                <div>Mode: <span className="text-slate-100">{useMock ? 'Mock OFBiz token' : 'Live token'}</span></div>
                <div className="break-all text-xs text-slate-400">{useMock ? 'Mock OFBiz token active' : `Token: ${token ? token.slice(0, 18) + '...' : 'none'}`}</div>
              </div>
            </div>
            <div className="bg-slate-900 border border-slate-800 rounded-xl p-4">
              <h2 className="font-medium mb-2">Quick Prompts</h2>
              <div className="flex flex-col gap-2">
                {QUICK_PROMPTS.map((qp) => (
                  <button key={qp.label} type="button" onClick={() => sendMessage(qp.prompt)} className="text-left text-sm px-3 py-2 rounded-lg bg-slate-800 hover:bg-slate-700 border border-slate-700">{qp.label}</button>
                ))}
              </div>
            </div>
          </aside>

          <main className="lg:col-span-3 bg-slate-900 border border-slate-800 rounded-xl flex flex-col min-h-[70vh]">
            <div className="p-4 border-b border-slate-800"><div className="text-sm text-slate-400">OFBiz Assistant Session ({username})</div></div>
            <div className="flex-1 overflow-auto p-4 space-y-4">
              {messages.map((m, i) => (
                <div key={i} className={`rounded-lg px-4 py-3 ${m.role === 'user' ? 'bg-sky-600/20 border border-sky-500/30 ml-8' : 'bg-slate-800/80 border border-slate-700 mr-8'}`}>
                  <div className="text-xs uppercase tracking-wide text-slate-400 mb-1">{m.role === 'user' ? 'You' : 'Assistant'}</div>
                  <div className="whitespace-pre-wrap text-sm">{m.text}</div>
                  {m.route && (
                    <div className="mt-2 text-xs text-sky-300 break-all">
                      Routed via Assistant → {m.route}
                    </div>
                  )}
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
              {busy && <div className="text-sm text-slate-400 italic">Consulting OFBiz Assistant...</div>}
              <div ref={bottomRef} />
            </div>
            <form onSubmit={(e) => { e.preventDefault(); sendMessage(); }} className="p-4 border-t border-slate-800 flex gap-2">
              <input value={input} onChange={(e) => setInput(e.target.value)} placeholder="Ask OFBiz assistant..." className="flex-1 rounded-lg bg-slate-950 border border-slate-700 px-3 py-2 outline-none focus:border-sky-500" />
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

export { QUICK_PROMPTS };

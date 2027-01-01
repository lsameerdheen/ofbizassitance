import { useEffect, useState } from 'react';
import { templateFields } from '../enterprise.js';

const TABS = [
  { id: 'alerts', label: 'Alerts' },
  { id: 'schedules', label: 'Schedules' },
  { id: 'tickets', label: 'Tickets' },
  { id: 'analytics', label: 'Analytics' },
  { id: 'templates', label: 'Templates' },
  { id: 'governance', label: 'Governance' },
  { id: 'action_log', label: 'Action Log' },
];

export default function EnterprisePanel({
  initialTab = 'alerts',
  alerts = [],
  tickets = [],
  analytics = null,
  templates = [],
  capabilities = null,
  role = 'admin',
  onClose,
  onRefreshAlerts,
  onRefreshTickets,
  onRefreshAnalytics,
  onTicketAction,
  onRunTemplate,
  onDeleteTemplate,
  onAddTemplate,
  onCommand,
  onOpenData,
}) {
  const [tab, setTab] = useState(initialTab);
  const [newName, setNewName] = useState('');
  const [newQuery, setNewQuery] = useState('');
  const [ruleText, setRuleText] = useState('');
  const [scheduleText, setScheduleText] = useState('');
  const [scheduleInterval, setScheduleInterval] = useState('60');
  const [scheduleDelivery, setScheduleDelivery] = useState('in_app');
  const [delegateText, setDelegateText] = useState('');
  const [bulkText, setBulkText] = useState('');
  const [compareText, setCompareText] = useState('');
  const [exportText, setExportText] = useState('orderId,status\nDEMO10090,ORDER_APPROVED\n');
  const [governanceData, setGovernanceData] = useState(null);
  const [actionLog, setActionLog] = useState([]);

  useEffect(() => {
    const onKey = (e) => { if (e.key === 'Escape') onClose?.(); };
    window.addEventListener('keydown', onKey);
    return () => window.removeEventListener('keydown', onKey);
  }, [onClose]);

  async function run(command, extra = {}) {
    if (!onCommand) return null;
    return onCommand(command, extra);
  }

  async function openTab(next) {
    setTab(next);
    if (next === 'governance') {
      const data = await run('capabilities');
      if (data?.capabilities) setGovernanceData(data.capabilities);
    }
    if (next === 'action_log') {
      const data = await run('action_log');
      if (data?.action_log) setActionLog(data.action_log);
      if (data?.structured_data) onOpenData?.(data.structured_data);
    }
    if (next === 'alerts') onRefreshAlerts?.();
    if (next === 'tickets') onRefreshTickets?.();
    if (next === 'analytics') onRefreshAnalytics?.();
  }

  const notif = governanceData?.notifications || [];
  const rules = governanceData?.alert_rules || capabilities?.alert_rules || [];
  const schedules = governanceData?.schedules || [];
  const anomalies = governanceData?.anomalies || [];
  const connectors = governanceData?.connectors || [];
  const sla = governanceData?.sla || null;
  const prompts = capabilities?.prompts || governanceData?.prompts || [];
  const bulkJobs = governanceData?.bulk_jobs || [];
  const exports = governanceData?.exports || [];

  return (
    <div className="fixed inset-0 bg-black/70 flex items-center justify-center p-4 z-50" role="dialog" aria-modal="true" aria-label="Enterprise Hub">
      <div className="w-full max-w-5xl max-h-[90vh] bg-slate-900 border border-slate-700 rounded-xl p-6 flex flex-col space-y-4">
        <div className="flex items-center justify-between gap-3">
          <div>
            <p className="text-xs uppercase tracking-widest text-sky-400">Enterprise Assistant Hub</p>
            <h2 className="text-xl font-semibold mt-1">Proactive Operations & Governance</h2>
          </div>
          <button type="button" onClick={onClose} className="px-3 py-2 text-sm rounded-lg bg-slate-800 hover:bg-slate-700 border border-slate-700">Close</button>
        </div>

        <div className="flex flex-wrap gap-2 border-b border-slate-800 pb-3" role="tablist" aria-label="Enterprise capabilities">
          {TABS.map((t) => (
            <button
              key={t.id}
              role="tab"
              aria-selected={tab === t.id}
              type="button"
              onClick={() => openTab(t.id)}
              className={`px-3 py-1.5 rounded-lg text-sm border ${tab === t.id ? 'bg-sky-600 border-sky-500' : 'bg-slate-800 border-slate-700 hover:bg-slate-700'}`}
            >
              {t.label}
              {t.id === 'alerts' && alerts.length > 0 && <span className="ml-2 text-xs px-1.5 rounded bg-amber-500/30">{alerts.length}</span>}
              {t.id === 'tickets' && tickets.length > 0 && <span className="ml-2 text-xs px-1.5 rounded bg-slate-600">{tickets.length}</span>}
            </button>
          ))}
        </div>

        <div className="flex-1 overflow-auto space-y-3 text-sm">
          {tab === 'alerts' && (
            <>
              <div className="flex items-center justify-between">
                <span className="text-xs text-slate-400">Grounded in live OFBiz shipment, AR invoice, and inventory data.</span>
                <button type="button" onClick={onRefreshAlerts} className="px-3 py-1.5 rounded bg-sky-600/20 border border-sky-500/40 text-sky-200 text-xs">Check Alerts Now</button>
              </div>
              {alerts.length === 0 ? (
                <p className="text-slate-400">No alerts loaded yet. Click "Check Alerts Now".</p>
              ) : alerts.map((a) => (
                <div key={a.id} className="rounded-lg border border-slate-800 bg-slate-950/60 p-3">
                  <div className="flex flex-wrap items-center gap-2">
                    <span className={`text-xs px-2 py-0.5 rounded font-semibold ${a.severity === 'critical' ? 'bg-red-600/30 text-red-100' : 'bg-amber-500/20 text-amber-200'}`}>
                      {String(a.severity || 'info').toUpperCase()}
                    </span>
                    <span className="font-medium">{a.title}</span>
                    <span className="text-xs text-slate-400">{a.category}</span>
                  </div>
                  <p className="text-xs text-slate-300 mt-1">{a.detail}</p>
                  <p className="text-xs text-sky-300 mt-1">{a.recommended_action}</p>
                </div>
              ))}
              <div className="rounded-lg border border-slate-800 bg-slate-950/60 p-3 space-y-2">
                <div className="text-xs font-medium text-slate-300">Proactive alert rules & notifications</div>
                <form onSubmit={async (e) => {
                  e.preventDefault();
                  if (!ruleText.trim()) return;
                  await run('alert_rule_create', { message: ruleText });
                  setRuleText('');
                  await onRefreshAlerts?.();
                }} className="flex flex-wrap gap-2">
                  <input value={ruleText} onChange={(e) => setRuleText(e.target.value)} aria-label="Alert rule" placeholder="Low stock | inventory | 1 | critical" className="flex-1 min-w-[220px] rounded bg-slate-900 border border-slate-700 px-2 py-1 text-xs" />
                  <button type="submit" className="px-3 py-1 rounded text-xs bg-sky-600 hover:bg-sky-500">Create rule</button>
                  <button type="button" onClick={() => run('notifications')} className="px-3 py-1 rounded text-xs bg-slate-800 hover:bg-slate-700 border border-slate-700">Notifications ({notif.filter((n) => !n.read).length})</button>
                </form>
                {rules.length > 0 && <div className="text-xs text-slate-400">{rules.map((r) => `${r.name} (${r.category}, threshold ${r.threshold})`).join(' | ')}</div>}
              </div>
            </>
          )}

          {tab === 'schedules' && (
            <>
              <p className="text-xs text-slate-400">Recurring queries run inside the assistant and deliver results to chat, in-app notifications, outbox, or email.</p>
              <form onSubmit={async (e) => {
                e.preventDefault();
                if (!scheduleText.trim()) return;
                await run('schedule_create', { message: `${scheduleText} | ${scheduleInterval} | ${scheduleDelivery}` });
                setScheduleText('');
                setGovernanceData((g) => g ? { ...g, schedules: [...(g.schedules || []), { id: 'pending', query: scheduleText, interval_minutes: Number(scheduleInterval), delivery: scheduleDelivery }] } : g);
              }} className="rounded-lg border border-slate-800 bg-slate-950/60 p-3 flex flex-wrap gap-2 items-center">
                <input value={scheduleText} onChange={(e) => setScheduleText(e.target.value)} aria-label="Scheduled query" placeholder="check inventory reservations" className="flex-[2] min-w-[200px] rounded bg-slate-900 border border-slate-700 px-2 py-1 text-xs" />
                <label className="text-xs text-slate-400">Every
                  <input value={scheduleInterval} onChange={(e) => setScheduleInterval(e.target.value)} type="number" min="5" aria-label="Interval minutes" className="ml-1 w-20 rounded bg-slate-900 border border-slate-700 px-2 py-1 text-xs" /> min
                </label>
                <select value={scheduleDelivery} onChange={(e) => setScheduleDelivery(e.target.value)} aria-label="Delivery option" className="rounded bg-slate-900 border border-slate-700 px-2 py-1 text-xs">
                  <option value="in_app">In-app</option>
                  <option value="chat">Chat</option>
                  <option value="outbox">Outbox file</option>
                  <option value="email">Email</option>
                </select>
                <button type="submit" className="px-3 py-1 rounded text-xs bg-sky-600 hover:bg-sky-500">Schedule</button>
              </form>
              {schedules.length === 0 ? <p className="text-slate-400">No scheduled queries yet.</p> : schedules.map((s) => (
                <div key={s.id} className="rounded-lg border border-slate-800 bg-slate-950/60 p-3 flex flex-wrap items-center justify-between gap-2">
                  <div>
                    <div className="font-medium">{s.query}</div>
                    <div className="text-xs text-slate-400">Every {s.interval_minutes} min · {s.delivery} · {s.active === false ? 'paused' : 'active'} · runs {s.run_count || 0}</div>
                  </div>
                  <button type="button" onClick={() => run('schedule_toggle', { action_id: s.id })} className="px-2.5 py-1 rounded text-xs bg-slate-800 hover:bg-slate-700 border border-slate-700">Toggle</button>
                </div>
              ))}
            </>
          )}

          {tab === 'tickets' && (
            <>
              <div className="flex items-center justify-between">
                <span className="text-xs text-slate-400">Human handoff queue persisted with the assistant outbox.</span>
                <button type="button" onClick={onRefreshTickets} className="px-3 py-1.5 rounded bg-sky-600/20 border border-sky-500/40 text-sky-200 text-xs">Refresh</button>
              </div>
              {sla && <div className="text-xs rounded-lg border border-slate-800 bg-slate-950/60 p-2">Approval SLA: {sla.open} open · {sla.overdue} overdue · {sla.total} total delegations</div>}
              {tickets.length === 0 ? (
                <p className="text-slate-400">No support tickets yet. Escalated requests appear here.</p>
              ) : tickets.map((t) => (
                <div key={t.ticket_id} className="rounded-lg border border-slate-800 bg-slate-950/60 p-3">
                  <div className="flex flex-wrap items-center gap-2">
                    <span className="font-medium text-sky-200">{t.ticket_id}</span>
                    <span className="text-xs px-2 py-0.5 rounded bg-slate-800 border border-slate-700">{t.status}</span>
                    <span className="text-xs text-slate-400">{t.domain} | {t.priority} | {t.created_at?.slice(0, 19)}</span>
                  </div>
                  <p className="text-xs text-slate-300 mt-1">{t.summary}</p>
                  <div className="flex gap-2 mt-2">
                    {t.status !== 'in_progress' && (
                      <button type="button" onClick={() => onTicketAction(t.ticket_id, 'in_progress')} className="px-2.5 py-1 rounded text-xs bg-slate-800 hover:bg-slate-700 border border-slate-700">Take over</button>
                    )}
                    {t.status !== 'resolved' && (
                      <button type="button" onClick={() => onTicketAction(t.ticket_id, 'resolved')} className="px-2.5 py-1 rounded text-xs bg-emerald-600/80 hover:bg-emerald-500">Resolve</button>
                    )}
                  </div>
                </div>
              ))}
              <form onSubmit={async (e) => {
                e.preventDefault();
                if (!delegateText.trim()) return;
                await run('delegate', { message: delegateText });
                setDelegateText('');
              }} className="rounded-lg border border-slate-800 bg-slate-950/60 p-3 flex flex-wrap gap-2">
                <input value={delegateText} onChange={(e) => setDelegateText(e.target.value)} aria-label="Approval delegation" placeholder="OFC-1001 | alice | 8" className="flex-1 min-w-[200px] rounded bg-slate-900 border border-slate-700 px-2 py-1 text-xs" />
                <button type="submit" className="px-3 py-1 rounded text-xs bg-sky-600 hover:bg-sky-500">Delegate with SLA</button>
              </form>
            </>
          )}

          {tab === 'analytics' && (
            <>
              <div className="flex items-center justify-between">
                <span className="text-xs text-slate-400">Assistant-only request, confirmation, and feedback metrics.</span>
                <button type="button" onClick={onRefreshAnalytics} className="px-3 py-1.5 rounded bg-sky-600/20 border border-sky-500/40 text-sky-200 text-xs">Refresh</button>
              </div>
              {!analytics ? (
                <p className="text-slate-400">No analytics loaded yet.</p>
              ) : (
                <>
                  <div className="grid grid-cols-2 sm:grid-cols-4 gap-2">
                    {[
                      ['Requests', analytics.requests],
                      ['Errors', analytics.errors],
                      ['Positive feedback', analytics.feedback?.positive],
                      ['Negative feedback', analytics.feedback?.negative],
                      ['Attachments', analytics.attachments],
                      ['Confirmations', Object.values(analytics.confirmations || {}).reduce((a, b) => a + b, 0)],
                      ['Enterprise actions', analytics.enterprise_actions ?? analytics.total_actions],
                    ].map(([label, value]) => (
                      <div key={label} className="rounded-lg border border-slate-800 bg-slate-950/60 p-3">
                        <div className="text-xs text-slate-400">{label}</div>
                        <div className="text-xl font-semibold mt-1">{value ?? 0}</div>
                      </div>
                    ))}
                  </div>
                  <div className="rounded-lg border border-slate-800 bg-slate-950/60 p-3 text-xs">
                    <div className="font-medium mb-1">Domain distribution</div>
                    <div className="text-slate-300">{Object.entries(analytics.by_domain || {}).map(([d, c]) => `${d}: ${c}`).join(' | ') || 'No requests yet'}</div>
                  </div>
                  {role === 'admin' && (
                    <div className="rounded-lg border border-slate-800 bg-slate-950/60 p-3 text-xs">
                      <div className="font-medium mb-1">Admin conversation analytics</div>
                      <div className="text-slate-300">{Object.entries(analytics.by_action || {}).slice(0, 12).map(([k, v]) => `${k}: ${v}`).join(' | ') || 'No enterprise actions yet'}</div>
                    </div>
                  )}
                  <div className="rounded-lg border border-slate-800 bg-slate-950/60 p-3 text-xs">
                    <div className="font-medium mb-1">OpenObserve grouped container logs</div>
                    <code className="text-sky-300 break-all">{analytics.openobserve_query || 'SELECT service_namespace, service_name, count(*) as c FROM "ofbiz_local" GROUP BY service_namespace, service_name'}</code>
                  </div>
                </>
              )}
            </>
          )}

          {tab === 'templates' && (
            <>
              <p className="text-xs text-slate-400">Saved parameterized operations run through the assistant. Use {'{{orderId}}'} style placeholders; click "Save as template" under any user query.</p>
              <form
                onSubmit={(e) => {
                  e.preventDefault();
                  if (onAddTemplate && newName.trim() && newQuery.trim()) {
                    onAddTemplate({ name: newName, query: newQuery });
                    setNewName('');
                    setNewQuery('');
                  }
                }}
                className="rounded-lg border border-slate-800 bg-slate-950/60 p-3 space-y-2"
              >
                <div className="text-xs font-medium text-slate-300">Create template</div>
                <div className="flex flex-wrap gap-2">
                  <input value={newName} onChange={(e) => setNewName(e.target.value)} placeholder="Template name" aria-label="Template name" className="flex-1 min-w-[160px] rounded bg-slate-900 border border-slate-700 px-2 py-1 text-xs" />
                  <input value={newQuery} onChange={(e) => setNewQuery(e.target.value)} placeholder="Query with {{orderId}} placeholders" aria-label="Template query" className="flex-[2] min-w-[220px] rounded bg-slate-900 border border-slate-700 px-2 py-1 text-xs" />
                  <button type="submit" className="px-3 py-1 rounded text-xs bg-sky-600 hover:bg-sky-500">Save</button>
                </div>
              </form>
              {templates.length === 0 ? (
                <p className="text-slate-400">No saved templates yet.</p>
              ) : templates.map((t) => (
                <div key={t.id} className="rounded-lg border border-slate-800 bg-slate-950/60 p-3">
                  <div className="flex flex-wrap items-center justify-between gap-2">
                    <span className="font-medium">{t.name}</span>
                    <div className="flex gap-2">
                      <button type="button" onClick={() => onRunTemplate(t)} className="px-2.5 py-1 rounded text-xs bg-sky-600 hover:bg-sky-500">Run</button>
                      <button type="button" onClick={() => onDeleteTemplate(t.id)} className="px-2.5 py-1 rounded text-xs bg-slate-800 hover:bg-slate-700 border border-slate-700">Delete</button>
                    </div>
                  </div>
                  <p className="text-xs text-slate-300 mt-1">{t.query}</p>
                  <p className="text-xs text-sky-300 mt-1">Parameters: {templateFields(t.query).map((f) => f.name).join(', ') || 'none'}</p>
                </div>
              ))}
              {prompts.length > 0 && (
                <div className="rounded-lg border border-slate-800 bg-slate-950/60 p-3 space-y-1">
                  <div className="text-xs font-medium text-slate-300">Role-based prompt library ({role})</div>
                  {prompts.map((p) => (
                    <button key={p.id} type="button" onClick={() => onRunTemplate({ id: p.id, name: p.title, query: p.query })} className="block w-full text-left text-xs text-sky-300 hover:underline">
                      {p.category} · {p.title}
                    </button>
                  ))}
                </div>
              )}
            </>
          )}

          {tab === 'governance' && (
            <>
              <p className="text-xs text-slate-400">Bulk operations, anomalies, comparison, lineage, connectors, export governance, and saved accessibility profiles.</p>
              <div className="grid grid-cols-1 md:grid-cols-2 gap-3">
                <form onSubmit={async (e) => {
                  e.preventDefault();
                  if (!bulkText.trim()) return;
                  await run('bulk_preview', { message: bulkText });
                  setBulkText('');
                }} className="rounded-lg border border-slate-800 bg-slate-950/60 p-3 space-y-2">
                  <div className="text-xs font-medium">Bulk operations (preview, limits & rollback)</div>
                  <input value={bulkText} onChange={(e) => setBulkText(e.target.value)} aria-label="Bulk operation" placeholder="Bulk approve sales invoices DEMO10001, DEMO10002" className="w-full rounded bg-slate-900 border border-slate-700 px-2 py-1 text-xs" />
                  <button type="submit" className="px-3 py-1 rounded text-xs bg-sky-600 hover:bg-sky-500">Preview bulk</button>
                  {bulkJobs.length > 0 && <div className="text-xs text-slate-400">Recent jobs: {bulkJobs.slice(0, 3).map((j) => `${j.id} (${j.status}, ${j.count})`).join(' | ')}</div>}
                </form>

                <form onSubmit={async (e) => {
                  e.preventDefault();
                  if (!compareText.trim()) return;
                  await run('comparison', { message: compareText });
                  setCompareText('');
                }} className="rounded-lg border border-slate-800 bg-slate-950/60 p-3 space-y-2">
                  <div className="text-xs font-medium">Comparison & cross-domain queries</div>
                  <input value={compareText} onChange={(e) => setCompareText(e.target.value)} aria-label="Comparison query" placeholder="DEMO10090 vs shipment 9998" className="w-full rounded bg-slate-900 border border-slate-700 px-2 py-1 text-xs" />
                  <div className="flex gap-2">
                    <button type="submit" className="px-3 py-1 rounded text-xs bg-sky-600 hover:bg-sky-500">Compare</button>
                    <button type="button" onClick={() => run('kpi_report')} className="px-3 py-1 rounded text-xs bg-slate-800 hover:bg-slate-700 border border-slate-700">KPI digest</button>
                    <button type="button" onClick={() => run('lineage_explain')} className="px-3 py-1 rounded text-xs bg-slate-800 hover:bg-slate-700 border border-slate-700">Explain lineage</button>
                  </div>
                </form>

                <div className="rounded-lg border border-slate-800 bg-slate-950/60 p-3 space-y-2">
                  <div className="text-xs font-medium">Anomaly review queue</div>
                  {anomalies.length === 0 ? <p className="text-xs text-slate-400">No anomalies scanned yet.</p> : anomalies.slice(0, 5).map((a) => (
                    <div key={a.id} className="text-xs flex flex-wrap items-center justify-between gap-2">
                      <span>{a.severity?.toUpperCase()} · {a.title}</span>
                      <span className="flex gap-1">
                        <button type="button" onClick={() => run('anomaly_review', { action_id: a.id, user_decision: 'acknowledged' })} className="px-2 py-0.5 rounded bg-slate-800 border border-slate-700">Acknowledge</button>
                        <button type="button" onClick={() => run('anomaly_review', { action_id: a.id, user_decision: 'escalated' })} className="px-2 py-0.5 rounded bg-amber-600/40">Escalate</button>
                      </span>
                    </div>
                  ))}
                  <button type="button" onClick={() => run('anomaly_scan')} className="px-3 py-1 rounded text-xs bg-sky-600/20 border border-sky-500/40 text-sky-200">Scan live OFBiz data</button>
                </div>

                <form onSubmit={async (e) => {
                  e.preventDefault();
                  const data = await run('export_governed', { message: exportText, action_id: `${role}-export.csv` });
                  if (data?.export_content) onOpenData?.({ title: 'Governed Export Receipt', subject: 'export_governance', columns: ['id', 'watermarked', 'sha256'], rows: [{ id: data.export?.id, watermarked: String(data.export?.watermarked), sha256: data.export?.sha256 }], count: 1 });
                }} className="rounded-lg border border-slate-800 bg-slate-950/60 p-3 space-y-2">
                  <div className="text-xs font-medium">Export governance (watermarking & audit)</div>
                  <textarea value={exportText} onChange={(e) => setExportText(e.target.value)} aria-label="Export content" rows={2} className="w-full rounded bg-slate-900 border border-slate-700 px-2 py-1 text-xs" />
                  <button type="submit" className="px-3 py-1 rounded text-xs bg-sky-600 hover:bg-sky-500">Create watermarked export</button>
                  {exports.length > 0 && <div className="text-xs text-slate-400">Last: {exports[0].filename} · sha256={exports[0].sha256}</div>}
                </form>

                <div className="rounded-lg border border-slate-800 bg-slate-950/60 p-3 space-y-2">
                  <div className="text-xs font-medium">Accessibility profiles & language</div>
                  <div className="flex flex-wrap gap-1">
                    {['default', 'low_vision', 'high_contrast', 'calm'].map((p) => (
                      <button key={p} type="button" onClick={() => run('accessibility_profile', { message: p })} className="px-2 py-1 rounded text-xs bg-slate-800 hover:bg-slate-700 border border-slate-700">{p.replace('_', ' ')}</button>
                    ))}
                  </div>
                  <div className="flex flex-wrap gap-1">
                    {['en', 'es', 'fr', 'de'].map((l) => (
                      <button key={l} type="button" onClick={() => run('language', { message: l })} className="px-2 py-1 rounded text-xs bg-slate-800 hover:bg-slate-700 border border-slate-700">{l.toUpperCase()}</button>
                    ))}
                  </div>
                </div>

                <div className="rounded-lg border border-slate-800 bg-slate-950/60 p-3 space-y-2">
                  <div className="text-xs font-medium">Admin connector marketplace</div>
                  {connectors.length === 0 ? <p className="text-xs text-slate-400">Admin role required.</p> : connectors.map((c) => (
                    <div key={c.id} className="text-xs flex items-center justify-between gap-2">
                      <span>{c.name} <span className="text-slate-400">({c.status})</span></span>
                      <button type="button" onClick={() => run('connectors', { action_id: c.id })} className="px-2 py-0.5 rounded bg-slate-800 border border-slate-700">Toggle</button>
                    </div>
                  ))}
                </div>
              </div>
            </>
          )}

          {tab === 'action_log' && (
            <>
              <div className="flex items-center justify-between">
                <span className="text-xs text-slate-400">Chronological assistant action log with role, status, and request IDs.</span>
                <button type="button" onClick={async () => { const data = await run('action_log'); if (data?.action_log) setActionLog(data.action_log); }} className="px-3 py-1.5 rounded bg-sky-600/20 border border-sky-500/40 text-sky-200 text-xs">Refresh</button>
              </div>
              {actionLog.length === 0 ? <p className="text-slate-400">No assistant actions recorded yet.</p> : (
                <div className="rounded-lg border border-slate-800 overflow-auto">
                  <table className="w-full text-left text-xs">
                    <thead className="bg-slate-800"><tr><th className="px-2 py-1">Time</th><th className="px-2 py-1">Action</th><th className="px-2 py-1">Role</th><th className="px-2 py-1">Status</th><th className="px-2 py-1">Detail</th></tr></thead>
                    <tbody>
                      {actionLog.map((e) => (
                        <tr key={e.id} className="border-t border-slate-800"><td className="px-2 py-1">{e.at?.slice(11, 19)}</td><td className="px-2 py-1 text-sky-300">{e.action}</td><td className="px-2 py-1">{e.role}</td><td className="px-2 py-1">{e.status}</td><td className="px-2 py-1 max-w-xs truncate">{e.detail}</td></tr>
                      ))}
                    </tbody>
                  </table>
                </div>
              )}
            </>
          )}
        </div>
      </div>
    </div>
  );
}

export default function ConfirmationCard({ spec, onConfirm, onDiscard, disabled = false }) {
  if (!spec) return null;
  const high = spec.risk === 'high';
  return (
    <div className="mt-3 rounded-lg border border-amber-500/50 bg-amber-500/10 p-3 space-y-2" role="group" aria-label={spec.title}>
      <div className="flex flex-wrap items-center gap-2">
        <span className={`text-xs px-2 py-0.5 rounded font-semibold ${high ? 'bg-red-600/30 text-red-100' : 'bg-amber-600/30 text-amber-100'}`}>
          {high ? 'DESTRUCTIVE ACTION' : 'WRITE ACTION'}
        </span>
        <span className="text-sm font-medium">{spec.title}</span>
        <span className="text-xs text-slate-400">{spec.domain} / {spec.action} / {spec.confirmation_id}</span>
      </div>
      <p className="text-xs text-slate-300">{spec.summary}</p>
      <p className="text-xs text-slate-200 bg-slate-950/60 rounded px-2 py-1">{spec.original_query}</p>
      {spec.fields?.length > 0 && (
        <div className="flex flex-wrap gap-1">
          {spec.fields.map((f) => <span key={f} className="text-xs px-2 py-0.5 rounded bg-slate-800 border border-slate-700 text-sky-200">{f}</span>)}
        </div>
      )}
      <div className="flex flex-wrap gap-2 pt-1">
        <button
          type="button"
          disabled={disabled}
          onClick={onConfirm}
          className="px-3 py-1.5 rounded text-xs font-medium bg-sky-600 hover:bg-sky-500 disabled:opacity-50"
        >
          {spec.confirmLabel || 'Confirm & execute'}
        </button>
        <button
          type="button"
          disabled={disabled}
          onClick={onDiscard}
          className="px-3 py-1.5 rounded text-xs bg-slate-800 hover:bg-slate-700 border border-slate-700 disabled:opacity-50"
        >
          {spec.cancelLabel || 'Discard'}
        </button>
      </div>
    </div>
  );
}

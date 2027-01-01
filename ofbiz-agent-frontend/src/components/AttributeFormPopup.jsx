import { useEffect, useState } from 'react';

export default function AttributeFormPopup({ spec, onSubmit, onClose }) {
  const [values, setValues] = useState({});
  const [error, setError] = useState('');

  useEffect(() => {
    const onKey = (e) => { if (e.key === 'Escape') onClose?.(); };
    window.addEventListener('keydown', onKey);
    return () => window.removeEventListener('keydown', onKey);
  }, [onClose]);

  if (!spec) return null;

  function handleSubmit(e) {
    e.preventDefault();
    const missing = (spec.fields || []).find((f) => f.required && !String(values[f.name] ?? '').trim());
    if (missing) {
      setError(`${missing.label} is required.`);
      return;
    }
    if (typeof spec.submitMessage === 'function') {
      onSubmit(spec.submitMessage(values));
      return;
    }
    const pairs = (spec.fields || [])
      .filter((f) => String(values[f.name] ?? '').trim())
      .map((f) => `${f.label}=${String(values[f.name]).trim()}`)
      .join(', ');
    onSubmit(`${spec.messagePrefix || 'Done. Here are the requested values:'} ${pairs}.`);
  }

  return (
    <div className="fixed inset-0 bg-black/70 flex items-center justify-center p-4 z-50" role="dialog" aria-modal="true" aria-label={spec.title}>
      <form onSubmit={handleSubmit} className="w-full max-w-xl bg-slate-900 border border-slate-700 rounded-xl p-6 space-y-4 max-h-[90vh] overflow-auto">
        <div className="flex items-start justify-between gap-3">
          <div>
            <p className="text-xs uppercase tracking-widest text-sky-400">
              {spec.mode === 'template' ? 'Parameterized Operation' : 'Multi-Value Input Form'}
            </p>
            <h2 className="text-xl font-semibold mt-1">{spec.title}</h2>
            <p className="text-xs text-slate-400 mt-1">
              Enter the required attribute values; submitting sends them as your answer to the assistant.
            </p>
          </div>
          <button type="button" onClick={onClose} className="px-3 py-2 text-sm rounded-lg bg-slate-800 hover:bg-slate-700 border border-slate-700">Close</button>
        </div>

        <div className="space-y-3">
          {(spec.fields || []).map((field) => (
            <label key={field.name} className="block">
              <span className="text-sm text-slate-300">
                {field.label}{field.required ? ' *' : ''}
              </span>
              {field.options && field.options.length ? (
                <select
                  aria-label={field.label}
                  value={values[field.name] || ''}
                  onChange={(e) => setValues({ ...values, [field.name]: e.target.value })}
                  className="mt-1 w-full rounded-lg bg-slate-950 border border-slate-700 px-3 py-2 text-sm outline-none focus:border-sky-500"
                >
                  <option value="">Select {field.label}</option>
                  {field.options.map((opt) => <option key={opt} value={opt}>{opt}</option>)}
                </select>
              ) : (
                <input
                  aria-label={field.label}
                  type={field.type || 'text'}
                  value={values[field.name] || ''}
                  onChange={(e) => setValues({ ...values, [field.name]: e.target.value })}
                  placeholder={field.placeholder || `Enter ${field.label}`}
                  className="mt-1 w-full rounded-lg bg-slate-950 border border-slate-700 px-3 py-2 text-sm outline-none focus:border-sky-500"
                />
              )}
            </label>
          ))}
        </div>

        {error && <div className="rounded-lg border border-red-500/40 bg-red-500/10 px-3 py-2 text-sm text-red-200">{error}</div>}

        <div className="flex justify-end gap-2 pt-2">
          <button type="button" onClick={onClose} className="px-4 py-2 rounded-lg bg-slate-800 hover:bg-slate-700 border border-slate-700">Cancel</button>
          <button type="submit" className="px-4 py-2 rounded-lg bg-sky-600 hover:bg-sky-500 font-medium">{spec.submitLabel || 'Submit and say done'}</button>
        </div>
      </form>
    </div>
  );
}

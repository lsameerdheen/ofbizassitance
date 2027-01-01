import { useState } from 'react';

// Single-value requests are answered inline in the conversation, never via the
// multi-value attribute form popup.
export default function SingleValueInline({ spec, disabled, onSubmit }) {
  const field = spec?.fields?.[0];
  const [value, setValue] = useState('');
  if (!field) return null;
  const inputId = `inline-${field.name}`;
  return (
    <form
      onSubmit={(e) => {
        e.preventDefault();
        if (!value.trim()) return;
        onSubmit(`${spec.messagePrefix || 'Done.'} ${field.label}=${value.trim()}.`);
      }}
      className="mt-2 rounded-lg border border-amber-500/40 bg-amber-500/10 p-2 flex flex-wrap items-center gap-2 text-xs"
    >
      <label className="flex-1 min-w-[160px]" htmlFor={inputId}>
        <span className="text-amber-200 font-medium">{field.label}</span>
        {Array.isArray(field.options) && field.options.length > 0 ? (
          <select
            id={inputId}
            aria-label={field.label}
            value={value}
            disabled={disabled}
            onChange={(e) => setValue(e.target.value)}
            className="mt-1 w-full rounded bg-slate-950 border border-slate-700 px-2 py-1 text-slate-100"
          >
            <option value="">Select {field.label}</option>
            {field.options.map((opt) => {
              const v = typeof opt === 'string' ? opt : String(opt.value ?? opt.label ?? '');
              const label = typeof opt === 'string' ? opt : String(opt.label ?? opt.value ?? '');
              return <option key={v} value={v}>{label}</option>;
            })}
          </select>
        ) : (
          <input
            id={inputId}
            aria-label={field.label}
            type={field.type || 'text'}
            value={value}
            disabled={disabled}
            onChange={(e) => setValue(e.target.value)}
            placeholder={field.placeholder || `Enter ${field.label}`}
            className="mt-1 w-full rounded bg-slate-950 border border-slate-700 px-2 py-1 text-slate-100"
          />
        )}
      </label>
      <button type="submit" disabled={disabled || !value.trim()} className="px-3 py-1.5 rounded bg-sky-600 hover:bg-sky-500 disabled:opacity-50 font-medium">
        {spec.submitLabel || 'Submit value'}
      </button>
    </form>
  );
}

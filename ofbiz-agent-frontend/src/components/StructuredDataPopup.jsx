import { useMemo, useState } from 'react';
import { filterRows, paginateRows, toCsv } from '../structured.js';

export default function StructuredDataPopup({ dataset, onClose, onGovernedExport, onDrillDown }) {
  const [search, setSearch] = useState('');
  const [columnFilters, setColumnFilters] = useState({});
  const [page, setPage] = useState(1);
  const [pageSize, setPageSize] = useState(10);
  const [sort, setSort] = useState({ column: '', direction: 'asc' });
  const [selectedRow, setSelectedRow] = useState(null);

  const columns = useMemo(() => dataset?.columns || [], [dataset?.columns]);
  const rawRows = useMemo(() => dataset?.rows || [], [dataset?.rows]);
  const rows = useMemo(() => {
    if (!sort.column) return rawRows;
    const factor = sort.direction === 'desc' ? -1 : 1;
    return [...rawRows].sort((a, b) => {
      const av = String(a?.[sort.column] ?? '');
      const bv = String(b?.[sort.column] ?? '');
      const an = Number(av);
      const bn = Number(bv);
      if (!Number.isNaN(an) && !Number.isNaN(bn) && av !== '' && bv !== '') return (an - bn) * factor;
      return av.localeCompare(bv, undefined, { numeric: true }) * factor;
    });
  }, [rawRows, sort]);

  const uniqueOptions = useMemo(() => {
    const map = {};
    columns.forEach((col) => {
      const values = [...new Set(rows.map((r) => String(r[col] ?? '')).filter(Boolean))];
      map[col] = values.length > 1 && values.length <= 8 ? values : null;
    });
    return map;
  }, [columns, rows]);

  const filtered = useMemo(() => filterRows(rows, search, columnFilters), [rows, search, columnFilters]);
  const paged = paginateRows(filtered, Math.min(page, Math.max(1, Math.ceil(filtered.length / pageSize))), pageSize);

  if (!dataset) return null;

  function exportCsv() {
    const csv = toCsv(dataset, filtered);
    const blob = new Blob([csv], { type: 'text/csv;charset=utf-8' });
    const url = URL.createObjectURL(blob);
    const link = document.createElement('a');
    link.href = url;
    link.download = `${String(dataset.subject || 'ofbiz-records').replace(/[^A-Za-z0-9_-]/g, '_')}.csv`;
    document.body.appendChild(link);
    link.click();
    document.body.removeChild(link);
    URL.revokeObjectURL(url);
  }

  return (
    <div className="fixed inset-0 bg-black/70 flex items-center justify-center p-4 z-50" role="dialog" aria-modal="true" aria-label={dataset.title}>
      <div className="w-full max-w-6xl max-h-[90vh] bg-slate-900 border border-slate-700 rounded-xl p-6 flex flex-col space-y-4">
        <div className="flex flex-wrap items-start justify-between gap-3">
          <div>
            <p className="text-xs uppercase tracking-widest text-sky-400">Structured OFBiz Data</p>
            <h2 className="text-xl font-semibold mt-1">{dataset.title}</h2>
            <p className="text-xs text-slate-400 mt-1">
              Dataset: {dataset.subject || dataset.sourceKey} | {rows.length} records | {columns.length} attributes
            </p>
          </div>
          <div className="flex items-center gap-2">
            {onGovernedExport && (
              <button type="button" onClick={() => onGovernedExport(dataset, filtered)} className="px-3 py-2 text-sm rounded-lg bg-slate-800 hover:bg-slate-700 border border-slate-700">Governed Export</button>
            )}
            <button type="button" onClick={exportCsv} className="px-3 py-2 text-sm rounded-lg bg-slate-800 hover:bg-slate-700 border border-slate-700">Export CSV</button>
            <button type="button" onClick={onClose} className="px-3 py-2 text-sm rounded-lg bg-slate-800 hover:bg-slate-700 border border-slate-700">Close</button>
          </div>
        </div>

        <div className="space-y-2">
          <label className="block">
            <span className="text-xs text-slate-400">Search all columns</span>
            <input
              value={search}
              onChange={(e) => { setSearch(e.target.value); setPage(1); }}
              placeholder="Filter records..."
              aria-label="Filter records"
              className="mt-1 w-full rounded-lg bg-slate-950 border border-slate-700 px-3 py-2 text-sm outline-none focus:border-sky-500"
            />
          </label>
          {columns.length > 0 && (
            <div className="grid grid-cols-1 sm:grid-cols-2 md:grid-cols-3 gap-2">
              {columns.slice(0, 9).map((col) => (
                <label key={col} className="block">
                  <span className="text-xs text-slate-400">{col}</span>
                  {uniqueOptions[col] ? (
                    <select
                      value={columnFilters[col] || ''}
                      onChange={(e) => { setColumnFilters({ ...columnFilters, [col]: e.target.value }); setPage(1); }}
                      aria-label={`Filter ${col}`}
                      className="mt-1 w-full rounded-lg bg-slate-950 border border-slate-700 px-2 py-1 text-sm"
                    >
                      <option value="">All</option>
                      {uniqueOptions[col].map((v) => <option key={v} value={v}>{v}</option>)}
                    </select>
                  ) : (
                    <input
                      value={columnFilters[col] || ''}
                      onChange={(e) => { setColumnFilters({ ...columnFilters, [col]: e.target.value }); setPage(1); }}
                      placeholder={`Filter ${col}`}
                      aria-label={`Filter ${col}`}
                      className="mt-1 w-full rounded-lg bg-slate-950 border border-slate-700 px-2 py-1 text-sm"
                    />
                  )}
                </label>
              ))}
            </div>
          )}
        </div>

        <div className="flex-1 overflow-auto rounded-lg border border-slate-800">
          <table className="w-full text-left text-xs">
            <thead className="bg-slate-800 text-slate-200 sticky top-0">
              <tr>{columns.map((col) => (
                <th key={col} className="px-3 py-2 font-medium whitespace-nowrap" aria-sort={sort.column === col ? (sort.direction === 'asc' ? 'ascending' : 'descending') : 'none'}>
                  <button type="button" onClick={() => setSort((s) => s.column === col ? { column: col, direction: s.direction === 'asc' ? 'desc' : 'asc' } : { column: col, direction: 'asc' })} className="hover:text-sky-300 text-left" aria-label={`Sort by ${col}`}>
                    {col}{sort.column === col ? (sort.direction === 'asc' ? ' ▲' : ' ▼') : ''}
                  </button>
                </th>
              ))}</tr>
            </thead>
            <tbody>
              {paged.rows.length ? paged.rows.map((row, idx) => (
                <tr key={idx} className="border-t border-slate-800 hover:bg-slate-800/60">
                  {columns.map((col) => (
                    <td key={col} className="px-3 py-2 text-slate-300 max-w-xs break-words">
                      <button type="button" onClick={() => setSelectedRow(row)} className="text-left hover:text-sky-300 underline-offset-2 hover:underline" aria-label={`Drill down into ${col} ${String(row[col] ?? '')}`}>
                        {String(row[col] ?? '')}
                      </button>
                    </td>
                  ))}
                </tr>
              )) : (
                <tr><td colSpan={Math.max(1, columns.length)} className="px-3 py-6 text-center text-slate-400">No records match the current filters.</td></tr>
              )}
            </tbody>
          </table>
        </div>

        {selectedRow && (
          <div className="rounded-lg border border-sky-500/40 bg-slate-950/70 p-3 text-xs space-y-2" role="region" aria-label="Record drill-down">
            <div className="flex items-center justify-between gap-2">
              <strong className="text-sky-200">Record drill-down</strong>
              <button type="button" onClick={() => setSelectedRow(null)} className="text-slate-300 hover:text-white">Close details</button>
            </div>
            <div className="grid grid-cols-1 sm:grid-cols-2 gap-1">
              {Object.entries(selectedRow).map(([k, v]) => <div key={k}><span className="text-slate-400">{k}: </span><span>{String(v ?? '')}</span></div>)}
            </div>
            {onDrillDown && (
              <button type="button" onClick={() => onDrillDown(selectedRow)} className="px-3 py-1 rounded bg-sky-600 hover:bg-sky-500 text-xs font-medium">Ask assistant about this record</button>
            )}
          </div>
        )}

        <div className="flex flex-wrap items-center justify-between gap-3 text-xs text-slate-400">
          <div>
            Showing {paged.start}-{paged.end} of {paged.total} records (filtered from {rows.length})
          </div>
          <div className="flex items-center gap-2">
            <label className="flex items-center gap-1">
              Rows per page
              <select
                value={pageSize}
                onChange={(e) => { setPageSize(Number(e.target.value)); setPage(1); }}
                aria-label="Rows per page"
                className="rounded bg-slate-950 border border-slate-700 px-2 py-1 text-slate-200"
              >
                {[5, 10, 25, 50].map((n) => <option key={n} value={n}>{n}</option>)}
              </select>
            </label>
            <button type="button" onClick={() => setPage((p) => Math.max(1, p - 1))} disabled={paged.page <= 1} className="px-3 py-1 rounded bg-slate-800 hover:bg-slate-700 disabled:opacity-40">Previous</button>
            <span>Page {paged.page} of {paged.totalPages}</span>
            <button type="button" onClick={() => setPage((p) => Math.min(paged.totalPages, p + 1))} disabled={paged.page >= paged.totalPages} className="px-3 py-1 rounded bg-slate-800 hover:bg-slate-700 disabled:opacity-40">Next</button>
          </div>
        </div>
      </div>
    </div>
  );
}

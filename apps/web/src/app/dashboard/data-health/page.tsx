'use client';

import { DATA_PIPELINES, METRIC_DEFINITIONS } from '@/lib/mock-data';
import PipelineGrid from '@/components/dashboard/PipelineGrid';
import { formatNumber, statusBg, timeAgo } from '@/lib/utils';
import { CheckCircle2, AlertCircle, Clock, XCircle, Database, Shield } from 'lucide-react';

export default function DataHealthPage() {
  const fresh = DATA_PIPELINES.filter(p => p.status === 'fresh').length;
  const stale = DATA_PIPELINES.filter(p => p.status === 'stale').length;
  const failed = DATA_PIPELINES.filter(p => p.status === 'failed').length;

  const certified = METRIC_DEFINITIONS.filter(m => m.certification === 'certified').length;
  const pending = METRIC_DEFINITIONS.filter(m => m.certification === 'pending').length;
  const disputed = METRIC_DEFINITIONS.filter(m => m.certification === 'disputed').length;

  const conflicts = METRIC_DEFINITIONS.filter(m => m.definitionConflicts > 0);

  return (
    <div className="max-w-7xl mx-auto space-y-6">
      {/* Header */}
      <div>
        <h1 className="text-2xl font-bold text-slate-900 flex items-center gap-2">
          <span>🔬</span> Data Platform Health & Trust
        </h1>
        <p className="text-sm text-slate-500 mt-1">Pipeline freshness, metric certification, and data quality — the foundation for trusting every number.</p>
      </div>

      {/* KPI Cards */}
      <div className="grid grid-cols-2 lg:grid-cols-4 gap-4">
        <div className="bg-white rounded-xl border border-slate-200 p-4 flex items-start gap-3">
          <CheckCircle2 className="w-5 h-5 text-emerald-500 mt-0.5 shrink-0" />
          <div>
            <p className="text-xs text-slate-500 font-medium">Fresh Pipelines</p>
            <p className="text-2xl font-bold text-emerald-600">{fresh}<span className="text-sm font-normal text-slate-400">/{DATA_PIPELINES.length}</span></p>
          </div>
        </div>
        <div className="bg-white rounded-xl border border-slate-200 p-4 flex items-start gap-3">
          <Clock className="w-5 h-5 text-amber-500 mt-0.5 shrink-0" />
          <div>
            <p className="text-xs text-slate-500 font-medium">Stale Pipelines</p>
            <p className="text-2xl font-bold text-amber-600">{stale}</p>
          </div>
        </div>
        <div className={`rounded-xl border p-4 flex items-start gap-3 ${failed > 0 ? 'bg-red-50 border-red-200' : 'bg-white border-slate-200'}`}>
          <XCircle className={`w-5 h-5 mt-0.5 shrink-0 ${failed > 0 ? 'text-red-500' : 'text-slate-300'}`} />
          <div>
            <p className={`text-xs font-medium ${failed > 0 ? 'text-red-600' : 'text-slate-500'}`}>Failed Pipelines</p>
            <p className={`text-2xl font-bold ${failed > 0 ? 'text-red-700' : 'text-slate-400'}`}>{failed}</p>
          </div>
        </div>
        <div className="bg-white rounded-xl border border-slate-200 p-4 flex items-start gap-3">
          <Shield className="w-5 h-5 text-blue-500 mt-0.5 shrink-0" />
          <div>
            <p className="text-xs text-slate-500 font-medium">Certified Metrics</p>
            <p className="text-2xl font-bold text-blue-600">{certified}<span className="text-sm font-normal text-slate-400">/{METRIC_DEFINITIONS.length}</span></p>
          </div>
        </div>
      </div>

      {/* Pipeline Grid */}
      <PipelineGrid pipelines={DATA_PIPELINES} />

      {/* Metric Certification */}
      <div className="bg-white rounded-xl border border-slate-200 p-6">
        <div className="flex items-center gap-2 mb-4">
          <Shield className="w-4 h-4 text-blue-600" />
          <h2 className="font-semibold text-slate-800">Metric Certification Status</h2>
          <span className="ml-auto text-xs text-slate-400">{certified} certified · {pending} pending · {disputed} disputed</span>
        </div>

        {/* Summary bar */}
        <div className="flex gap-1 h-2 rounded-full overflow-hidden mb-4">
          <div className="bg-emerald-400 rounded-l-full" style={{ width: `${(certified/METRIC_DEFINITIONS.length)*100}%` }} />
          <div className="bg-amber-400" style={{ width: `${(pending/METRIC_DEFINITIONS.length)*100}%` }} />
          <div className="bg-red-400 rounded-r-full" style={{ width: `${(disputed/METRIC_DEFINITIONS.length)*100}%` }} />
        </div>
        <div className="flex gap-4 text-xs text-slate-500 mb-4">
          <span className="flex items-center gap-1"><span className="w-2 h-2 rounded-full bg-emerald-400 inline-block" /> Certified ({certified})</span>
          <span className="flex items-center gap-1"><span className="w-2 h-2 rounded-full bg-amber-400 inline-block" /> Pending ({pending})</span>
          <span className="flex items-center gap-1"><span className="w-2 h-2 rounded-full bg-red-400 inline-block" /> Disputed ({disputed})</span>
        </div>

        <div className="overflow-x-auto">
          <table className="w-full text-sm">
            <thead>
              <tr className="border-b border-slate-100">
                <th className="text-left text-xs text-slate-500 font-medium pb-2">Metric</th>
                <th className="text-left text-xs text-slate-500 font-medium pb-2">Owner</th>
                <th className="text-left text-xs text-slate-500 font-medium pb-2">Used in</th>
                <th className="text-right text-xs text-slate-500 font-medium pb-2">Conflicts</th>
                <th className="text-right text-xs text-slate-500 font-medium pb-2">Status</th>
              </tr>
            </thead>
            <tbody>
              {METRIC_DEFINITIONS.map(m => (
                <tr key={m.id} className="border-b border-slate-50 hover:bg-slate-50">
                  <td className="py-2">
                    <div className="font-medium text-slate-800">{m.displayName}</div>
                    <div className="text-xs text-slate-400">{m.name}</div>
                  </td>
                  <td className="py-2 text-slate-600 text-xs">{m.owner}</td>
                  <td className="py-2 text-xs text-slate-500">{m.usedInViews.join(', ') || '—'}</td>
                  <td className="py-2 text-right">
                    {m.definitionConflicts > 0
                      ? <span className="text-red-600 font-medium text-xs">{m.definitionConflicts} conflict{m.definitionConflicts > 1 ? 's' : ''}</span>
                      : <span className="text-slate-300 text-xs">—</span>}
                  </td>
                  <td className="py-2 text-right">
                    <span className={`inline-flex items-center px-2 py-0.5 rounded-full text-xs font-medium border ${statusBg(m.certification)}`}>
                      {m.certification}
                      {m.certifiedAt && m.certification === 'certified' && ` · ${m.certifiedAt}`}
                    </span>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>

      {/* Definition Conflicts */}
      {conflicts.length > 0 && (
        <div className="bg-white rounded-xl border border-slate-200 p-6">
          <div className="flex items-center gap-2 mb-4">
            <AlertCircle className="w-4 h-4 text-red-500" />
            <h2 className="font-semibold text-slate-800">Definition Conflicts Requiring Resolution</h2>
          </div>
          <div className="space-y-3">
            {conflicts.map(m => (
              <div key={m.id} className="p-3 bg-red-50 border border-red-200 rounded-lg">
                <div className="font-medium text-sm text-slate-800">{m.displayName}</div>
                <div className="text-xs text-slate-500 mt-0.5">Owner: {m.owner} · {m.definitionConflicts} conflicting definition{m.definitionConflicts > 1 ? 's' : ''} across source systems</div>
                <div className="text-xs text-red-700 mt-1 font-medium">Action: Schedule governance workshop to agree canonical definition before next certification.</div>
              </div>
            ))}
          </div>
        </div>
      )}
    </div>
  );
}

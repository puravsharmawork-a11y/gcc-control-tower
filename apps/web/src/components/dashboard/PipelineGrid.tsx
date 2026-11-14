'use client';

import type { DataPipeline } from '@/lib/types';
import { formatNumber, timeAgo, statusBg } from '@/lib/utils';
import { CheckCircle2, AlertTriangle, XCircle, RefreshCw, Database } from 'lucide-react';

interface PipelineGridProps {
  pipelines: DataPipeline[];
}

function StatusIcon({ status }: { status: DataPipeline['status'] }) {
  if (status === 'fresh')   return <CheckCircle2 className="w-4 h-4 text-emerald-500" />;
  if (status === 'stale')   return <AlertTriangle className="w-4 h-4 text-amber-500" />;
  if (status === 'failed')  return <XCircle className="w-4 h-4 text-red-500" />;
  if (status === 'running') return <RefreshCw className="w-4 h-4 text-blue-500 animate-spin" />;
  return null;
}

export default function PipelineGrid({ pipelines }: PipelineGridProps) {
  const failed = pipelines.filter(p => p.status === 'failed');
  const stale = pipelines.filter(p => p.status === 'stale');

  return (
    <div className="bg-white rounded-xl border border-slate-200 p-6">
      <div className="flex items-center gap-2 mb-4">
        <Database className="w-4 h-4 text-blue-600" />
        <div>
          <h2 className="font-semibold text-slate-800">Data Pipeline Status</h2>
          <p className="text-xs text-slate-500">Source: Dagster Orchestration · {pipelines.length} pipelines monitored</p>
        </div>
        <div className="ml-auto flex gap-2 text-xs">
          <span className="text-emerald-600 font-medium">{pipelines.filter(p => p.status === 'fresh').length} fresh</span>
          <span className="text-slate-300">·</span>
          <span className="text-amber-600 font-medium">{stale.length} stale</span>
          <span className="text-slate-300">·</span>
          <span className="text-red-600 font-medium">{failed.length} failed</span>
        </div>
      </div>

      {/* Alert: failures */}
      {failed.length > 0 && (
        <div className="mb-4 p-3 bg-red-50 border border-red-200 rounded-lg">
          <div className="text-xs text-red-800 font-medium mb-1">⚠ {failed.length} pipeline{failed.length > 1 ? 's' : ''} failed</div>
          {failed.map(p => (
            <div key={p.id} className="text-xs text-red-700">
              {p.name} · Last attempted: {timeAgo(p.lastRunAt)} · Owner: {p.owner}
            </div>
          ))}
        </div>
      )}

      {/* Grid */}
      <div className="grid grid-cols-1 md:grid-cols-2 gap-3">
        {pipelines.map(p => {
          const duration = p.lastRunDurationMs > 0
            ? p.lastRunDurationMs > 60000
              ? `${Math.round(p.lastRunDurationMs / 60000)}m`
              : `${Math.round(p.lastRunDurationMs / 1000)}s`
            : '—';

          return (
            <div key={p.id} className={`flex items-start gap-3 p-3 rounded-lg border ${
              p.status === 'failed' ? 'bg-red-50 border-red-200' :
              p.status === 'stale' ? 'bg-amber-50 border-amber-200' :
              'bg-slate-50 border-slate-100'
            }`}>
              <StatusIcon status={p.status} />
              <div className="flex-1 min-w-0">
                <div className="flex items-center justify-between gap-1">
                  <span className="text-sm font-medium text-slate-800 truncate">{p.name}</span>
                  <span className={`inline-flex items-center px-1.5 py-0.5 rounded text-xs font-medium border shrink-0 ${statusBg(p.status)}`}>
                    {p.status}
                  </span>
                </div>
                <div className="text-xs text-slate-500 mt-0.5">
                  {p.sourceSystem} · Owner: {p.owner}
                </div>
                <div className="text-xs text-slate-400 mt-0.5">
                  Last run: {timeAgo(p.lastRunAt)}
                  {duration !== '—' && ` · took ${duration}`}
                  {p.affectsMetrics.length > 0 && ` · affects: ${p.affectsMetrics.join(', ')}`}
                </div>
              </div>
            </div>
          );
        })}
      </div>
    </div>
  );
}

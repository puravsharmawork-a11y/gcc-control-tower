'use client';

import { CLOSE_STAGES, CLOSE_TASKS, RECON_EXCEPTIONS, METRIC_TILES } from '@/lib/mock-data';
import KPICard from '@/components/dashboard/KPICard';
import CloseTracker from '@/components/dashboard/CloseTracker';
import ReconciliationTable from '@/components/dashboard/ReconciliationTable';
import { formatNumber, formatCurrency, statusBg } from '@/lib/utils';
import { AlertTriangle, CheckCircle2, Clock, Users } from 'lucide-react';

export default function FinancePage() {
  const closeTile = METRIC_TILES.find(m => m.name === 'close_progress')!;

  const totalExceptions = RECON_EXCEPTIONS.length;
  const oldestDays = Math.max(...RECON_EXCEPTIONS.map(r => r.daysOpen));
  const totalAmount = RECON_EXCEPTIONS.reduce((s, r) => s + r.amount, 0);
  const escalated = RECON_EXCEPTIONS.filter(r => r.status === 'escalated').length;

  const atRiskTasks = CLOSE_TASKS.filter(t => t.status === 'at_risk' || t.status === 'blocked');

  return (
    <div className="max-w-7xl mx-auto space-y-6">
      {/* Header */}
      <div>
        <h1 className="text-2xl font-bold text-slate-900 flex items-center gap-2">
          <span>🏦</span> Finance Control Tower
        </h1>
        <p className="text-sm text-slate-500 mt-1">Month-end close progress, reconciliation exceptions, and SLA tracking — November 2026</p>
      </div>

      {/* KPIs */}
      <div className="grid grid-cols-2 lg:grid-cols-4 gap-4">
        <div className="bg-white rounded-xl border border-slate-200 p-4">
          <p className="text-xs text-slate-500 font-medium">Close Progress</p>
          <p className="text-2xl font-bold text-slate-900 mt-1">58%</p>
          <p className="text-xs text-slate-400 mt-1">Nov 2026 · 7 stages</p>
        </div>
        <div className="bg-white rounded-xl border border-slate-200 p-4">
          <p className="text-xs text-slate-500 font-medium">Open Exceptions</p>
          <p className="text-2xl font-bold text-orange-600 mt-1">{formatNumber(totalExceptions)}</p>
          <p className="text-xs text-slate-400 mt-1">Oldest: {oldestDays} days · {escalated} escalated</p>
        </div>
        <div className="bg-white rounded-xl border border-slate-200 p-4">
          <p className="text-xs text-slate-500 font-medium">Total Exception Value</p>
          <p className="text-2xl font-bold text-slate-900 mt-1">{formatCurrency(totalAmount)}</p>
          <p className="text-xs text-slate-400 mt-1">Across {totalExceptions} items</p>
        </div>
        <div className={`rounded-xl border p-4 ${atRiskTasks.length > 0 ? 'bg-amber-50 border-amber-200' : 'bg-white border-slate-200'}`}>
          <p className={`text-xs font-medium ${atRiskTasks.length > 0 ? 'text-amber-600' : 'text-slate-500'}`}>At-Risk / Blocked Tasks</p>
          <p className={`text-2xl font-bold mt-1 ${atRiskTasks.length > 0 ? 'text-amber-700' : 'text-slate-900'}`}>{atRiskTasks.length}</p>
          <p className="text-xs text-slate-400 mt-1">Requires immediate action</p>
        </div>
      </div>

      {/* Close Tracker */}
      <CloseTracker stages={CLOSE_STAGES} tasks={CLOSE_TASKS} />

      {/* At-Risk Tasks */}
      {atRiskTasks.length > 0 && (
        <div className="bg-white rounded-xl border border-slate-200 p-6">
          <div className="flex items-center gap-2 mb-4">
            <AlertTriangle className="w-4 h-4 text-amber-500" />
            <h2 className="font-semibold text-slate-800">Tasks Requiring Attention</h2>
          </div>
          <div className="space-y-3">
            {atRiskTasks.map(task => (
              <div key={task.id} className={`flex items-start gap-4 p-3 rounded-lg border ${task.status === 'blocked' ? 'bg-red-50 border-red-200' : 'bg-amber-50 border-amber-200'}`}>
                <div className="flex-1">
                  <div className="text-sm font-medium text-slate-800">{task.taskName}</div>
                  <div className="text-xs text-slate-500 mt-0.5">
                    {task.stageName} · {task.functionName} · Owner: {task.owner}
                  </div>
                </div>
                <div className="text-right shrink-0">
                  <span className={`inline-flex items-center px-2 py-0.5 rounded-full text-xs font-medium border ${statusBg(task.status)}`}>
                    {task.status.replace('_', ' ')}
                  </span>
                  {task.daysOverdue && (
                    <p className="text-xs text-red-600 mt-1 font-medium">{task.daysOverdue}d overdue</p>
                  )}
                </div>
              </div>
            ))}
          </div>
        </div>
      )}

      {/* Reconciliation Table */}
      <ReconciliationTable exceptions={RECON_EXCEPTIONS} />
    </div>
  );
}

'use client';

import Link from 'next/link';
import { METRIC_TILES, EARLY_WARNINGS, CLOSE_STAGES } from '@/lib/mock-data';
import KPICard from '@/components/dashboard/KPICard';
import { ArrowRight, Download, TrendingUp, AlertTriangle, CheckCircle2, Clock } from 'lucide-react';
import { formatNumber } from '@/lib/utils';

export default function DashboardOverview() {
  const activeWarnings = EARLY_WARNINGS.filter(w => !w.acknowledged);
  const topMetrics = METRIC_TILES.slice(0, 4);
  const closeStage = CLOSE_STAGES.find(s => s.status === 'in_progress' || s.status === 'at_risk');
  const closeProgress = Math.round(
    CLOSE_STAGES.reduce((s, st) => s + st.pctComplete * st.totalTasks, 0) /
    CLOSE_STAGES.reduce((s, st) => s + st.totalTasks, 0)
  );

  return (
    <div className="max-w-7xl mx-auto space-y-6">
      {/* Header */}
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-bold text-slate-900">GCC Control Tower</h1>
          <p className="text-sm text-slate-500 mt-0.5">November 2026 · Illustrative data · India GCC Finance</p>
        </div>
        <button className="inline-flex items-center gap-2 bg-blue-600 hover:bg-blue-700 text-white text-sm font-medium px-4 py-2 rounded-lg transition">
          <Download className="w-4 h-4" />
          Executive Brief
        </button>
      </div>

      {/* Top KPIs */}
      <div className="grid grid-cols-2 lg:grid-cols-4 gap-4">
        {topMetrics.map(m => <KPICard key={m.name} metric={m} compact />)}
      </div>

      {/* Two-column layout */}
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        {/* Close Status */}
        <div className="lg:col-span-2 bg-white rounded-xl border border-slate-200 p-6">
          <div className="flex items-center justify-between mb-4">
            <div>
              <h2 className="font-semibold text-slate-800">November 2026 Close</h2>
              <p className="text-xs text-slate-500 mt-0.5">Month-end close progress by stage</p>
            </div>
            <Link href="/dashboard/finance" className="text-xs text-blue-600 hover:text-blue-700 flex items-center gap-1 font-medium">
              Full view <ArrowRight className="w-3 h-3" />
            </Link>
          </div>
          <div className="mb-4">
            <div className="flex items-center justify-between mb-1">
              <span className="text-xs text-slate-500">Overall progress</span>
              <span className="text-sm font-semibold text-slate-800">{closeProgress}%</span>
            </div>
            <div className="w-full bg-slate-100 rounded-full h-2">
              <div className="bg-blue-500 h-2 rounded-full transition-all" style={{ width: `${closeProgress}%` }} />
            </div>
          </div>
          <div className="space-y-2">
            {CLOSE_STAGES.map(stage => (
              <div key={stage.id} className="flex items-center gap-3">
                <div className="w-24 text-xs text-slate-600 truncate shrink-0">{stage.name}</div>
                <div className="flex-1 bg-slate-100 rounded-full h-1.5">
                  <div
                    className={`h-1.5 rounded-full ${stage.status === 'complete' ? 'bg-emerald-500' : stage.status === 'at_risk' ? 'bg-amber-400' : stage.status === 'blocked' ? 'bg-red-500' : 'bg-blue-400'}`}
                    style={{ width: `${stage.pctComplete}%` }}
                  />
                </div>
                <span className="text-xs text-slate-500 w-10 text-right shrink-0">{stage.pctComplete}%</span>
                <div className="w-4 shrink-0">
                  {stage.status === 'complete' && <CheckCircle2 className="w-3.5 h-3.5 text-emerald-500" />}
                  {stage.status === 'at_risk' && <AlertTriangle className="w-3.5 h-3.5 text-amber-500" />}
                  {stage.status === 'blocked' && <AlertTriangle className="w-3.5 h-3.5 text-red-500" />}
                  {stage.status === 'not_started' && <Clock className="w-3.5 h-3.5 text-slate-300" />}
                </div>
              </div>
            ))}
          </div>
          {closeStage && (
            <div className="mt-4 p-3 bg-amber-50 border border-amber-200 rounded-lg">
              <p className="text-xs text-amber-800 font-medium">
                ⚠ Current bottleneck: <strong>{closeStage.name}</strong> — owned by {closeStage.owner} · due {closeStage.dueDate}
              </p>
            </div>
          )}
        </div>

        {/* Quick Links */}
        <div className="space-y-4">
          <div className="bg-white rounded-xl border border-slate-200 p-5">
            <h2 className="font-semibold text-slate-800 mb-3">The Five HQ Questions</h2>
            <div className="space-y-2">
              {[
                { q: 'How big is your India team?', a: `${formatNumber(847)} people · target 900`, ok: true },
                { q: 'Is finance running smoothly?', a: `Close ${closeProgress}% done`, ok: closeProgress > 60 },
                { q: 'Can I trust the numbers?', a: '11/15 metrics certified', ok: true },
                { q: 'Are you using technology?', a: '234 processes automated', ok: true },
                { q: 'Why give India more scope?', a: '$2.34M savings YTD', ok: true },
              ].map((item, i) => (
                <div key={i} className="flex items-start gap-2 text-xs">
                  <div className={`mt-0.5 w-2 h-2 rounded-full shrink-0 ${item.ok ? 'bg-emerald-400' : 'bg-amber-400'}`} />
                  <div>
                    <div className="text-slate-500">{item.q}</div>
                    <div className="font-medium text-slate-800">{item.a}</div>
                  </div>
                </div>
              ))}
            </div>
          </div>

          <div className="bg-white rounded-xl border border-slate-200 p-5">
            <div className="flex items-center gap-2 mb-3">
              <TrendingUp className="w-4 h-4 text-blue-600" />
              <h2 className="font-semibold text-slate-800">Quick Navigation</h2>
            </div>
            <div className="space-y-2">
              {[
                { label: 'GCC Value & Scale', href: '/dashboard/value-scale', desc: 'Headcount, cost, scope' },
                { label: 'Finance Control Tower', href: '/dashboard/finance', desc: 'Close, reconciliation' },
                { label: 'Data Platform Health', href: '/dashboard/data-health', desc: 'Pipelines, certification' },
                { label: 'Ask AI', href: '/dashboard/ask-ai', desc: 'Plain-English questions' },
              ].map(item => (
                <Link key={item.href} href={item.href} className="flex items-center justify-between p-2 rounded-lg hover:bg-slate-50 transition group">
                  <div>
                    <div className="text-sm font-medium text-slate-700 group-hover:text-blue-700">{item.label}</div>
                    <div className="text-xs text-slate-400">{item.desc}</div>
                  </div>
                  <ArrowRight className="w-3.5 h-3.5 text-slate-300 group-hover:text-blue-500" />
                </Link>
              ))}
            </div>
          </div>
        </div>
      </div>
    </div>
  );
}

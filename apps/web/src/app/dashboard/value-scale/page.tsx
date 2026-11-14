'use client';

import { METRIC_TILES, FUNCTIONS, HEADCOUNT_HISTORY, SCOPE_ITEMS, SLA_METRICS } from '@/lib/mock-data';
import KPICard from '@/components/dashboard/KPICard';
import {
  BarChart, Bar, LineChart, Line, XAxis, YAxis, Tooltip,
  ResponsiveContainer, CartesianGrid, Legend, Cell,
} from 'recharts';
import { formatCurrency, formatPercent, formatNumber, statusBg } from '@/lib/utils';
import { Users, TrendingDown, DollarSign, ArrowUpRight } from 'lucide-react';

const COLORS = ['#3b82f6','#8b5cf6','#ec4899','#f59e0b','#10b981','#06b6d4','#f97316','#84cc16'];

export default function ValueScalePage() {
  const headcountTile = METRIC_TILES.find(m => m.name === 'headcount_total')!;
  const attritionTile = METRIC_TILES.find(m => m.name === 'attrition_rate')!;
  const costTile = METRIC_TILES.find(m => m.name === 'cost_per_fte')!;
  const workTile = METRIC_TILES.find(m => m.name === 'work_moved_hq')!;
  const savingsTile = METRIC_TILES.find(m => m.name === 'automation_savings')!;

  const totalHeadcount = FUNCTIONS.reduce((s, f) => s + f.headcount, 0);

  // Aggregate 12-month headcount trend
  const hcTrend = HEADCOUNT_HISTORY[0].history.map((pt, i) => ({
    date: pt.date.slice(5), // "11"
    total: HEADCOUNT_HISTORY.reduce((s, fh) => s + fh.history[i].value, 0),
  }));

  // US equivalent cost savings data
  const usCostPerFte = 95000;
  const indiaCostPerFte = 18200;
  const totalFte = 847;
  const costSavings = [
    { name: 'US Cost', value: usCostPerFte, fill: '#e2e8f0' },
    { name: 'India Cost', value: indiaCostPerFte, fill: '#3b82f6' },
    { name: 'Saving/FTE', value: usCostPerFte - indiaCostPerFte, fill: '#10b981' },
  ];

  return (
    <div className="max-w-7xl mx-auto space-y-6">
      {/* Header */}
      <div>
        <h1 className="text-2xl font-bold text-slate-900 flex items-center gap-2">
          <span>🔭</span> GCC Value & Scale
        </h1>
        <p className="text-sm text-slate-500 mt-1">Are we growing efficiently, and are we proving our value to HQ?</p>
      </div>

      {/* KPI Row */}
      <div className="grid grid-cols-2 lg:grid-cols-5 gap-4">
        {[headcountTile, attritionTile, costTile, workTile, savingsTile].map(m => (
          <KPICard key={m.name} metric={m} compact />
        ))}
      </div>

      {/* Charts Row 1 */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        {/* Headcount Trend */}
        <div className="bg-white rounded-xl border border-slate-200 p-6">
          <h2 className="font-semibold text-slate-800 mb-1">Total Headcount Trend</h2>
          <p className="text-xs text-slate-500 mb-4">Last 13 months · Source: HRIS (Workday) · Certified</p>
          <ResponsiveContainer width="100%" height={200}>
            <LineChart data={hcTrend}>
              <CartesianGrid strokeDasharray="3 3" stroke="#f1f5f9" />
              <XAxis dataKey="date" tick={{ fontSize: 11 }} />
              <YAxis tick={{ fontSize: 11 }} domain={[700, 950]} />
              <Tooltip formatter={(v: number) => [formatNumber(v), 'Headcount']} />
              <Line type="monotone" dataKey="total" stroke="#3b82f6" strokeWidth={2} dot={false} />
            </LineChart>
          </ResponsiveContainer>
        </div>

        {/* Attrition by Function */}
        <div className="bg-white rounded-xl border border-slate-200 p-6">
          <h2 className="font-semibold text-slate-800 mb-1">Attrition Rate by Function (TTM)</h2>
          <p className="text-xs text-slate-500 mb-4">Target: ≤10% · Source: HRIS (Workday) · Certified</p>
          <ResponsiveContainer width="100%" height={200}>
            <BarChart data={FUNCTIONS.map(f => ({ name: f.name.split(' ')[0], rate: f.attritionRate }))} layout="vertical">
              <CartesianGrid strokeDasharray="3 3" stroke="#f1f5f9" horizontal={false} />
              <XAxis type="number" tick={{ fontSize: 11 }} domain={[0, 25]} unit="%" />
              <YAxis dataKey="name" type="category" tick={{ fontSize: 10 }} width={70} />
              <Tooltip formatter={(v: number) => [`${v}%`, 'Attrition']} />
              <Bar dataKey="rate" radius={[0, 4, 4, 0]}>
                {FUNCTIONS.map(f => (
                  <Cell key={f.id} fill={f.attritionRate > 15 ? '#ef4444' : f.attritionRate > 12 ? '#f59e0b' : '#10b981'} />
                ))}
              </Bar>
            </BarChart>
          </ResponsiveContainer>
        </div>
      </div>

      {/* Charts Row 2 */}
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        {/* Headcount by Function */}
        <div className="bg-white rounded-xl border border-slate-200 p-6">
          <h2 className="font-semibold text-slate-800 mb-1">Headcount by Function</h2>
          <p className="text-xs text-slate-500 mb-4">Total: {formatNumber(totalHeadcount)} · Target: 900</p>
          <ResponsiveContainer width="100%" height={180}>
            <BarChart data={FUNCTIONS.map((f, i) => ({ name: f.name.split(' ').slice(-1)[0], hc: f.headcount, fill: COLORS[i] }))}>
              <CartesianGrid strokeDasharray="3 3" stroke="#f1f5f9" />
              <XAxis dataKey="name" tick={{ fontSize: 10 }} />
              <YAxis tick={{ fontSize: 11 }} />
              <Tooltip formatter={(v: number) => [formatNumber(v), 'Headcount']} />
              <Bar dataKey="hc" radius={[4, 4, 0, 0]}>
                {FUNCTIONS.map((_, i) => <Cell key={i} fill={COLORS[i]} />)}
              </Bar>
            </BarChart>
          </ResponsiveContainer>
        </div>

        {/* Cost vs US equivalent */}
        <div className="bg-white rounded-xl border border-slate-200 p-6">
          <h2 className="font-semibold text-slate-800 mb-1">Cost vs US Equivalent</h2>
          <p className="text-xs text-slate-500 mb-4">Annual cost per FTE · Source: Finance ERP · Certified</p>
          <ResponsiveContainer width="100%" height={180}>
            <BarChart data={costSavings}>
              <CartesianGrid strokeDasharray="3 3" stroke="#f1f5f9" />
              <XAxis dataKey="name" tick={{ fontSize: 11 }} />
              <YAxis tick={{ fontSize: 11 }} tickFormatter={v => `$${(v/1000).toFixed(0)}k`} />
              <Tooltip formatter={(v: number) => [formatCurrency(v), 'Cost/FTE']} />
              <Bar dataKey="value" radius={[4, 4, 0, 0]}>
                {costSavings.map((d, i) => <Cell key={i} fill={d.fill} />)}
              </Bar>
            </BarChart>
          </ResponsiveContainer>
          <div className="mt-3 p-3 bg-emerald-50 rounded-lg border border-emerald-200">
            <p className="text-xs text-emerald-800 font-medium">
              Total savings vs US equivalent: <strong>{formatCurrency((usCostPerFte - indiaCostPerFte) * totalFte)}/year</strong>
            </p>
          </div>
        </div>

        {/* Scope Expansion */}
        <div className="bg-white rounded-xl border border-slate-200 p-6">
          <h2 className="font-semibold text-slate-800 mb-1">Scope Expansion by Quarter</h2>
          <p className="text-xs text-slate-500 mb-4">Processes moved from HQ to India GCC</p>
          <div className="space-y-3">
            {SCOPE_ITEMS.map(item => (
              <div key={item.quarter} className="flex items-start gap-3">
                <div className="w-14 text-xs font-medium text-slate-600 shrink-0 mt-0.5">{item.quarter}</div>
                <div className="flex-1">
                  <div className="flex items-center gap-1 text-xs text-slate-800 font-medium">
                    <ArrowUpRight className="w-3 h-3 text-emerald-600" />
                    {item.processesAdded} processes · {item.fteEquivalentAdded} FTE-eq
                  </div>
                  <div className="text-xs text-slate-500 mt-0.5">{item.description}</div>
                </div>
              </div>
            ))}
          </div>
        </div>
      </div>

      {/* SLA Table */}
      <div className="bg-white rounded-xl border border-slate-200 p-6">
        <h2 className="font-semibold text-slate-800 mb-4">SLA Performance by Function</h2>
        <div className="overflow-x-auto">
          <table className="w-full text-sm">
            <thead>
              <tr className="border-b border-slate-100">
                <th className="text-left text-xs text-slate-500 font-medium pb-2">Function</th>
                <th className="text-right text-xs text-slate-500 font-medium pb-2">Target</th>
                <th className="text-right text-xs text-slate-500 font-medium pb-2">Actual</th>
                <th className="text-right text-xs text-slate-500 font-medium pb-2">Headcount</th>
                <th className="text-right text-xs text-slate-500 font-medium pb-2">Cost/FTE</th>
                <th className="text-right text-xs text-slate-500 font-medium pb-2">Status</th>
              </tr>
            </thead>
            <tbody>
              {FUNCTIONS.map(f => (
                <tr key={f.id} className="border-b border-slate-50 hover:bg-slate-50">
                  <td className="py-2 font-medium text-slate-800">{f.name}</td>
                  <td className="py-2 text-right text-slate-500">95%</td>
                  <td className="py-2 text-right font-medium text-slate-800">{formatPercent(f.slaScore)}</td>
                  <td className="py-2 text-right text-slate-600">{formatNumber(f.headcount)}</td>
                  <td className="py-2 text-right text-slate-600">{formatCurrency(f.costPerFte)}</td>
                  <td className="py-2 text-right">
                    <span className={`inline-flex items-center px-2 py-0.5 rounded-full text-xs font-medium border ${f.slaScore >= 95 ? statusBg('certified') : f.slaScore >= 90 ? statusBg('pending') : statusBg('failed')}`}>
                      {f.slaScore >= 95 ? '✓ On target' : f.slaScore >= 90 ? '⚠ Near miss' : '✗ Below target'}
                    </span>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
        <p className="text-xs text-slate-400 mt-3">Source: Close Tracker + HRIS · SLA metric certification: pending (definition conflict with HQ version)</p>
      </div>
    </div>
  );
}

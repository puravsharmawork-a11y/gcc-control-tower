'use client';

import type { ReconException } from '@/lib/types';
import { formatCurrency, statusBg } from '@/lib/utils';
import { AlertTriangle } from 'lucide-react';
import { useState } from 'react';

interface ReconciliationTableProps {
  exceptions: ReconException[];
}

export default function ReconciliationTable({ exceptions }: ReconciliationTableProps) {
  const [sortBy, setSortBy] = useState<'daysOpen' | 'amount'>('daysOpen');
  const sorted = [...exceptions].sort((a, b) =>
    sortBy === 'daysOpen' ? b.daysOpen - a.daysOpen : b.amount - a.amount
  );

  const ageBadge = (days: number) => {
    if (days > 30) return 'bg-red-50 text-red-700 border-red-200';
    if (days > 14) return 'bg-amber-50 text-amber-700 border-amber-200';
    return 'bg-slate-50 text-slate-600 border-slate-200';
  };

  return (
    <div className="bg-white rounded-xl border border-slate-200 p-6">
      <div className="flex items-center justify-between mb-4">
        <div className="flex items-center gap-2">
          <AlertTriangle className="w-4 h-4 text-orange-500" />
          <div>
            <h2 className="font-semibold text-slate-800">Reconciliation Exceptions</h2>
            <p className="text-xs text-slate-500">Source: Oracle ERP · Certified · {exceptions.length} open items</p>
          </div>
        </div>
        <div className="flex gap-2">
          <button
            onClick={() => setSortBy('daysOpen')}
            className={`text-xs px-3 py-1 rounded-lg border transition ${sortBy === 'daysOpen' ? 'bg-blue-50 border-blue-200 text-blue-700 font-medium' : 'border-slate-200 text-slate-500 hover:bg-slate-50'}`}
          >
            By age
          </button>
          <button
            onClick={() => setSortBy('amount')}
            className={`text-xs px-3 py-1 rounded-lg border transition ${sortBy === 'amount' ? 'bg-blue-50 border-blue-200 text-blue-700 font-medium' : 'border-slate-200 text-slate-500 hover:bg-slate-50'}`}
          >
            By amount
          </button>
        </div>
      </div>

      <div className="overflow-x-auto">
        <table className="w-full text-sm">
          <thead>
            <tr className="border-b border-slate-100">
              <th className="text-left text-xs text-slate-500 font-medium pb-2 w-6">#</th>
              <th className="text-left text-xs text-slate-500 font-medium pb-2">Account</th>
              <th className="text-left text-xs text-slate-500 font-medium pb-2">Function</th>
              <th className="text-left text-xs text-slate-500 font-medium pb-2">Owner</th>
              <th className="text-right text-xs text-slate-500 font-medium pb-2">Amount</th>
              <th className="text-right text-xs text-slate-500 font-medium pb-2">Age (days)</th>
              <th className="text-right text-xs text-slate-500 font-medium pb-2">Status</th>
            </tr>
          </thead>
          <tbody>
            {sorted.map((ex, i) => (
              <tr key={ex.id} className="border-b border-slate-50 hover:bg-slate-50 transition">
                <td className="py-2.5 text-slate-400 text-xs">{i + 1}</td>
                <td className="py-2.5">
                  <span className="font-medium text-slate-800">{ex.account}</span>
                </td>
                <td className="py-2.5 text-slate-500 text-xs">{ex.functionName}</td>
                <td className="py-2.5 text-slate-600 text-xs">{ex.owner}</td>
                <td className="py-2.5 text-right font-medium text-slate-800">{formatCurrency(ex.amount)}</td>
                <td className="py-2.5 text-right">
                  <span className={`inline-flex items-center px-2 py-0.5 rounded-full text-xs font-medium border ${ageBadge(ex.daysOpen)}`}>
                    {ex.daysOpen}d
                  </span>
                </td>
                <td className="py-2.5 text-right">
                  <span className={`inline-flex items-center px-2 py-0.5 rounded-full text-xs font-medium border ${statusBg(ex.status)}`}>
                    {ex.status.replace('_', ' ')}
                  </span>
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
      <p className="text-xs text-slate-400 mt-3">Items &gt;30 days old require CFO-level escalation per finance policy.</p>
    </div>
  );
}

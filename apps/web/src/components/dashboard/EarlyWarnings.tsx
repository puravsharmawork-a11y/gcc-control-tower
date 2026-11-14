'use client';

import type { EarlyWarning } from '@/lib/types';
import Link from 'next/link';
import { AlertTriangle, AlertCircle, Info, X } from 'lucide-react';
import { useState } from 'react';

interface EarlyWarningsProps {
  warnings: EarlyWarning[];
}

export default function EarlyWarnings({ warnings }: EarlyWarningsProps) {
  const [dismissed, setDismissed] = useState<Set<string>>(new Set());
  const visible = warnings.filter(w => !dismissed.has(w.id));
  if (visible.length === 0) return null;

  const LevelIcon = ({ level }: { level: EarlyWarning['level'] }) => {
    if (level === 'critical') return <AlertCircle className="w-4 h-4 text-red-500 shrink-0" />;
    if (level === 'warning')  return <AlertTriangle className="w-4 h-4 text-amber-500 shrink-0" />;
    return <Info className="w-4 h-4 text-blue-500 shrink-0" />;
  };

  const bgColor = (level: EarlyWarning['level']) =>
    level === 'critical' ? 'bg-red-50 border-red-200' :
    level === 'warning' ? 'bg-amber-50 border-amber-200' :
    'bg-blue-50 border-blue-200';

  return (
    <div className="border-b border-slate-200 bg-white px-6 py-2 space-y-1.5">
      {visible.map(w => (
        <div key={w.id} className={`flex items-start gap-3 p-2.5 rounded-lg border ${bgColor(w.level)}`}>
          <LevelIcon level={w.level} />
          <div className="flex-1 min-w-0">
            <span className="text-xs font-semibold text-slate-800">{w.title}</span>
            <span className="text-xs text-slate-600 ml-2">{w.description}</span>
            <Link href={w.view} className="text-xs text-blue-600 hover:underline ml-2 font-medium">View →</Link>
          </div>
          <button
            onClick={() => setDismissed(prev => new Set([...prev, w.id]))}
            className="text-slate-400 hover:text-slate-600 ml-2 shrink-0"
          >
            <X className="w-3.5 h-3.5" />
          </button>
        </div>
      ))}
    </div>
  );
}

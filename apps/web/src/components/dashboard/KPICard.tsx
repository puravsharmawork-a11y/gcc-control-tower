'use client';

import { TrendingUp, TrendingDown, Minus, CheckCircle2, AlertCircle, Clock } from 'lucide-react';
import { SparklineChart } from './SparklineChart';
import type { MetricTile } from '@/lib/types';
import { formatNumber, formatCurrency, formatPercent, timeAgo, cn } from '@/lib/utils';

interface KPICardProps {
  metric: MetricTile;
  compact?: boolean;
}

function formatValue(metric: MetricTile): string {
  if (metric.prefix === '$') return formatCurrency(metric.value);
  if (metric.unit === '%') return formatPercent(metric.value);
  return (metric.prefix ?? '') + formatNumber(metric.value) + (metric.suffix?.replace(' people','').replace(' processes','').replace('% done','%') ?? '');
}

export default function KPICard({ metric, compact = false }: KPICardProps) {
  const { trust } = metric;

  const certIcon = trust.certification === 'certified'
    ? <CheckCircle2 className="w-3 h-3 text-emerald-500" />
    : trust.certification === 'pending'
    ? <Clock className="w-3 h-3 text-amber-500" />
    : <AlertCircle className="w-3 h-3 text-red-500" />;

  const deltaIcon = metric.deltaDirection === 'up'
    ? <TrendingUp className="w-3 h-3" />
    : metric.deltaDirection === 'down'
    ? <TrendingDown className="w-3 h-3" />
    : <Minus className="w-3 h-3" />;

  // For attrition, "down" is good; for most metrics "up" is good
  const isPositiveDelta = metric.name === 'attrition_rate' || metric.name === 'cost_per_fte'
    ? metric.deltaDirection === 'down'
    : metric.deltaDirection === 'up';

  const deltaColor = isPositiveDelta ? 'text-emerald-600' : metric.deltaDirection === 'flat' ? 'text-slate-400' : 'text-red-600';

  const targetPct = metric.target
    ? Math.min(100, Math.round((metric.value / metric.target) * 100))
    : null;

  return (
    <div className={cn(
      'bg-white rounded-xl border border-slate-200 hover:shadow-sm transition-shadow',
      compact ? 'p-4' : 'p-5'
    )}>
      {/* Title */}
      <p className="text-xs text-slate-500 font-medium leading-tight">{metric.displayName}</p>

      {/* Value + Delta */}
      <div className="flex items-end justify-between mt-2">
        <div>
          <span className={cn('font-bold text-slate-900 leading-none', compact ? 'text-xl' : 'text-2xl')}>
            {formatValue(metric)}
          </span>
          {metric.target && (
            <span className="text-xs text-slate-400 ml-2">
              / {metric.prefix === '$' ? formatCurrency(metric.target) : metric.target}
            </span>
          )}
        </div>
        <div className={cn('flex items-center gap-1 text-xs font-medium', deltaColor)}>
          {deltaIcon}
          {metric.deltaPct > 0 ? '+' : ''}{metric.deltaPct.toFixed(1)}%
        </div>
      </div>

      {/* Target bar */}
      {targetPct !== null && (
        <div className="mt-2">
          <div className="w-full bg-slate-100 rounded-full h-1">
            <div
              className={cn('h-1 rounded-full', targetPct >= 100 ? 'bg-emerald-400' : targetPct >= 80 ? 'bg-blue-400' : 'bg-amber-400')}
              style={{ width: `${Math.min(targetPct, 100)}%` }}
            />
          </div>
        </div>
      )}

      {/* Sparkline */}
      {!compact && metric.trend.length > 0 && (
        <div className="mt-3 h-10">
          <SparklineChart data={metric.trend} color="#3b82f6" />
        </div>
      )}

      {/* Trust indicator */}
      <div className="mt-2 flex items-center gap-1 text-xs text-slate-400">
        {certIcon}
        <span className="truncate">{trust.source}</span>
        <span className="shrink-0">· {timeAgo(trust.asOf)}</span>
      </div>
    </div>
  );
}

import { type ClassValue, clsx } from 'clsx';
import { twMerge } from 'tailwind-merge';

export function cn(...inputs: ClassValue[]) {
  return twMerge(clsx(inputs));
}

export function formatNumber(value: number, decimals = 0): string {
  return new Intl.NumberFormat('en-IN', {
    minimumFractionDigits: decimals,
    maximumFractionDigits: decimals,
  }).format(value);
}

export function formatCurrency(value: number, currency = 'USD'): string {
  return new Intl.NumberFormat('en-US', {
    style: 'currency',
    currency,
    maximumFractionDigits: 0,
  }).format(value);
}

export function formatPercent(value: number, decimals = 1): string {
  return `${value.toFixed(decimals)}%`;
}

export function timeAgo(isoString: string): string {
  const diff = Date.now() - new Date(isoString).getTime();
  const hours = Math.floor(diff / 3_600_000);
  if (hours < 1) return 'just now';
  if (hours < 24) return `${hours}h ago`;
  const days = Math.floor(hours / 24);
  return `${days}d ago`;
}

export function statusColor(status: string): string {
  const map: Record<string, string> = {
    complete: 'text-emerald-600',
    fresh: 'text-emerald-600',
    certified: 'text-emerald-600',
    in_progress: 'text-blue-600',
    running: 'text-blue-600',
    at_risk: 'text-amber-600',
    stale: 'text-amber-600',
    pending: 'text-amber-600',
    blocked: 'text-red-600',
    failed: 'text-red-600',
    disputed: 'text-red-600',
    not_started: 'text-slate-400',
  };
  return map[status] ?? 'text-slate-500';
}

export function statusBg(status: string): string {
  const map: Record<string, string> = {
    complete: 'bg-emerald-50 text-emerald-700 border-emerald-200',
    fresh: 'bg-emerald-50 text-emerald-700 border-emerald-200',
    certified: 'bg-emerald-50 text-emerald-700 border-emerald-200',
    in_progress: 'bg-blue-50 text-blue-700 border-blue-200',
    running: 'bg-blue-50 text-blue-700 border-blue-200',
    at_risk: 'bg-amber-50 text-amber-700 border-amber-200',
    stale: 'bg-amber-50 text-amber-700 border-amber-200',
    pending: 'bg-amber-50 text-amber-700 border-amber-200',
    blocked: 'bg-red-50 text-red-700 border-red-200',
    failed: 'bg-red-50 text-red-700 border-red-200',
    disputed: 'bg-red-50 text-red-700 border-red-200',
    not_started: 'bg-slate-50 text-slate-500 border-slate-200',
    open: 'bg-orange-50 text-orange-700 border-orange-200',
    in_review: 'bg-blue-50 text-blue-700 border-blue-200',
    escalated: 'bg-red-50 text-red-700 border-red-200',
  };
  return map[status] ?? 'bg-slate-50 text-slate-600 border-slate-200';
}

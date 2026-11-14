'use client';

import Link from 'next/link';
import { usePathname, useRouter } from 'next/navigation';
import { cn } from '@/lib/utils';
import type { User } from '@/lib/types';
import {
  LayoutDashboard, TrendingUp, Building2, Database, Bot,
  Settings, ChevronLeft, Shield, LogOut,
} from 'lucide-react';

interface SidebarProps {
  open: boolean;
  pathname: string;
  user: User;
  onToggle: () => void;
}

const NAV_ITEMS = [
  { label: 'Overview',              href: '/dashboard',              icon: LayoutDashboard },
  { label: 'GCC Value & Scale',     href: '/dashboard/value-scale',  icon: TrendingUp },
  { label: 'Finance Control Tower', href: '/dashboard/finance',      icon: Building2 },
  { label: 'Data Platform Health',  href: '/dashboard/data-health',  icon: Database },
  { label: 'Ask AI',                href: '/dashboard/ask-ai',       icon: Bot },
];

export default function Sidebar({ open, pathname, user, onToggle }: SidebarProps) {
  const router = useRouter();

  const handleLogout = () => {
    localStorage.removeItem('gcc_user');
    router.push('/');
  };

  return (
    <aside className={cn(
      'bg-slate-900 flex flex-col transition-all duration-200 shrink-0',
      open ? 'w-60' : 'w-14'
    )}>
      {/* Logo */}
      <div className="flex items-center gap-3 px-4 py-5 border-b border-slate-800">
        <div className="w-7 h-7 bg-blue-500 rounded-lg flex items-center justify-center shrink-0">
          <Shield className="w-4 h-4 text-white" />
        </div>
        {open && (
          <div className="flex-1 min-w-0">
            <div className="text-white text-sm font-semibold truncate">GCC Control Tower</div>
            <div className="text-slate-500 text-xs truncate">Nov 2026 · Pilot</div>
          </div>
        )}
        <button onClick={onToggle} className="text-slate-500 hover:text-white transition shrink-0">
          <ChevronLeft className={cn('w-4 h-4 transition-transform', !open && 'rotate-180')} />
        </button>
      </div>

      {/* Navigation */}
      <nav className="flex-1 px-2 py-4 space-y-1 overflow-y-auto">
        {NAV_ITEMS.map(item => {
          const active = pathname === item.href;
          const Icon = item.icon;
          return (
            <Link
              key={item.href}
              href={item.href}
              className={cn(
                'flex items-center gap-3 px-3 py-2.5 rounded-lg transition text-sm',
                active
                  ? 'bg-blue-600 text-white'
                  : 'text-slate-400 hover:bg-slate-800 hover:text-white'
              )}
              title={!open ? item.label : undefined}
            >
              <Icon className="w-4 h-4 shrink-0" />
              {open && <span className="truncate">{item.label}</span>}
            </Link>
          );
        })}
      </nav>

      {/* User + Logout */}
      <div className="border-t border-slate-800 p-3">
        {open ? (
          <div className="flex items-center gap-3 px-2 py-2 rounded-lg">
            <div className="w-7 h-7 rounded-full bg-blue-500 flex items-center justify-center shrink-0 text-white text-xs font-bold">
              {user.name?.[0] ?? 'U'}
            </div>
            <div className="flex-1 min-w-0">
              <div className="text-white text-xs font-medium truncate">{user.name}</div>
              <div className="text-slate-500 text-xs truncate">{user.role.replace('_', ' ')}</div>
            </div>
            <button onClick={handleLogout} className="text-slate-500 hover:text-white transition" title="Logout">
              <LogOut className="w-3.5 h-3.5" />
            </button>
          </div>
        ) : (
          <button onClick={handleLogout} className="w-full flex items-center justify-center py-2 text-slate-500 hover:text-white transition" title="Logout">
            <LogOut className="w-4 h-4" />
          </button>
        )}
      </div>
    </aside>
  );
}

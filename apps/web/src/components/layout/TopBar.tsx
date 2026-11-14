'use client';

import type { User } from '@/lib/types';
import { Menu, Download, Bell, HelpCircle } from 'lucide-react';

interface TopBarProps {
  user: User;
  onMenuToggle: () => void;
}

export default function TopBar({ user, onMenuToggle }: TopBarProps) {
  const now = new Date();
  const dateStr = now.toLocaleDateString('en-IN', { weekday: 'long', day: 'numeric', month: 'long', year: 'numeric' });

  return (
    <header className="bg-white border-b border-slate-200 px-6 py-3 flex items-center justify-between shrink-0">
      <div className="flex items-center gap-4">
        <button onClick={onMenuToggle} className="text-slate-500 hover:text-slate-700 md:hidden">
          <Menu className="w-5 h-5" />
        </button>
        <div className="text-xs text-slate-500">{dateStr}</div>
        <div className="hidden sm:flex items-center gap-1.5 text-xs bg-amber-50 border border-amber-200 text-amber-700 px-2 py-1 rounded-full font-medium">
          <span className="w-1.5 h-1.5 rounded-full bg-amber-500 inline-block" />
          Illustrative data · Pilot
        </div>
      </div>
      <div className="flex items-center gap-3">
        <button className="inline-flex items-center gap-1.5 text-xs text-slate-600 hover:text-slate-800 border border-slate-200 hover:border-slate-300 px-3 py-1.5 rounded-lg transition font-medium">
          <Download className="w-3.5 h-3.5" />
          Export Brief
        </button>
        <button className="relative text-slate-500 hover:text-slate-700 transition">
          <Bell className="w-4 h-4" />
          <span className="absolute -top-0.5 -right-0.5 w-2 h-2 bg-red-500 rounded-full" />
        </button>
        <div className="w-7 h-7 rounded-full bg-blue-500 flex items-center justify-center text-white text-xs font-bold">
          {user.name?.[0] ?? 'U'}
        </div>
      </div>
    </header>
  );
}

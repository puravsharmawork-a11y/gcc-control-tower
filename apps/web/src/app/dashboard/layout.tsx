'use client';

import { useEffect, useState } from 'react';
import { useRouter, usePathname } from 'next/navigation';
import Sidebar from '@/components/layout/Sidebar';
import TopBar from '@/components/layout/TopBar';
import EarlyWarnings from '@/components/dashboard/EarlyWarnings';
import { EARLY_WARNINGS } from '@/lib/mock-data';
import type { User } from '@/lib/types';

export default function DashboardLayout({ children }: { children: React.ReactNode }) {
  const router = useRouter();
  const pathname = usePathname();
  const [user, setUser] = useState<User | null>(null);
  const [sidebarOpen, setSidebarOpen] = useState(true);

  useEffect(() => {
    const stored = localStorage.getItem('gcc_user');
    if (!stored) { router.push('/'); return; }
    try {
      setUser(JSON.parse(stored) as User);
    } catch {
      localStorage.removeItem('gcc_user');
      router.push('/');
    }
  }, [router]);

  if (!user) return (
    <div className="min-h-screen bg-slate-900 flex items-center justify-center">
      <div className="text-white text-sm animate-pulse">Loading…</div>
    </div>
  );

  const activeWarnings = EARLY_WARNINGS.filter(w => !w.acknowledged);

  return (
    <div className="flex h-screen bg-slate-50 overflow-hidden">
      <Sidebar open={sidebarOpen} pathname={pathname} user={user} onToggle={() => setSidebarOpen(!sidebarOpen)} />
      <div className="flex-1 flex flex-col min-w-0 overflow-hidden">
        <TopBar user={user} onMenuToggle={() => setSidebarOpen(!sidebarOpen)} />
        {activeWarnings.length > 0 && <EarlyWarnings warnings={activeWarnings} />}
        <main className="flex-1 overflow-y-auto p-6">
          {children}
        </main>
      </div>
    </div>
  );
}

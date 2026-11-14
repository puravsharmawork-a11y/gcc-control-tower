'use client';

import ChatInterface from '@/components/dashboard/ChatInterface';
import { SUGGESTED_QUESTIONS } from '@/lib/mock-data';
import { Bot, Shield, AlertOctagon } from 'lucide-react';

export default function AskAIPage() {
  return (
    <div className="max-w-4xl mx-auto space-y-4">
      {/* Header */}
      <div>
        <h1 className="text-2xl font-bold text-slate-900 flex items-center gap-2">
          <span>🤖</span> Ask AI
        </h1>
        <p className="text-sm text-slate-500 mt-1">Ask questions in plain English. Answers come only from certified GCC data with citations.</p>
      </div>

      {/* How it works */}
      <div className="grid grid-cols-1 sm:grid-cols-3 gap-3">
        <div className="bg-white rounded-xl border border-slate-200 p-4 flex items-start gap-3">
          <Bot className="w-5 h-5 text-blue-500 mt-0.5 shrink-0" />
          <div>
            <div className="text-xs font-semibold text-slate-700">Tool-based answers</div>
            <div className="text-xs text-slate-500 mt-0.5">Fetches from certified metrics, never guesses.</div>
          </div>
        </div>
        <div className="bg-white rounded-xl border border-slate-200 p-4 flex items-start gap-3">
          <Shield className="w-5 h-5 text-emerald-500 mt-0.5 shrink-0" />
          <div>
            <div className="text-xs font-semibold text-slate-700">Always cited</div>
            <div className="text-xs text-slate-500 mt-0.5">Every answer shows source, owner, and freshness.</div>
          </div>
        </div>
        <div className="bg-white rounded-xl border border-slate-200 p-4 flex items-start gap-3">
          <AlertOctagon className="w-5 h-5 text-amber-500 mt-0.5 shrink-0" />
          <div>
            <div className="text-xs font-semibold text-slate-700">Refuses on missing data</div>
            <div className="text-xs text-slate-500 mt-0.5">Will not speculate without certified data.</div>
          </div>
        </div>
      </div>

      {/* Chat Interface */}
      <ChatInterface suggestedQuestions={SUGGESTED_QUESTIONS} />
    </div>
  );
}

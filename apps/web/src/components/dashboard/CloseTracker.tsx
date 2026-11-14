'use client';

import type { CloseStage, CloseTask } from '@/lib/types';
import { CheckCircle2, AlertTriangle, Clock, XCircle, Circle } from 'lucide-react';
import { statusBg } from '@/lib/utils';

interface CloseTrackerProps {
  stages: CloseStage[];
  tasks: CloseTask[];
}

function StageIcon({ status }: { status: CloseStage['status'] }) {
  if (status === 'complete')    return <CheckCircle2 className="w-5 h-5 text-emerald-500" />;
  if (status === 'at_risk')     return <AlertTriangle className="w-5 h-5 text-amber-500" />;
  if (status === 'blocked')     return <XCircle className="w-5 h-5 text-red-500" />;
  if (status === 'in_progress') return <Circle className="w-5 h-5 text-blue-500 fill-blue-100" />;
  return <Clock className="w-5 h-5 text-slate-300" />;
}

export default function CloseTracker({ stages, tasks }: CloseTrackerProps) {
  return (
    <div className="bg-white rounded-xl border border-slate-200 p-6">
      <div className="mb-5">
        <h2 className="font-semibold text-slate-800">Month-End Close Tracker — November 2026</h2>
        <p className="text-xs text-slate-500 mt-0.5">Source: Close Tracker (Internal) · Certified · Updated 2026-11-13 08:00 IST</p>
      </div>

      {/* Stage Pipeline */}
      <div className="relative">
        {/* Connector line */}
        <div className="absolute left-5 top-5 bottom-5 w-0.5 bg-slate-100" />

        <div className="space-y-4">
          {stages.map((stage) => {
            const stageTasks = tasks.filter(t => t.stageName === stage.name);
            return (
              <div key={stage.id} className={`relative flex items-start gap-4 pl-0 ${stage.status !== 'not_started' ? '' : 'opacity-60'}`}>
                {/* Icon */}
                <div className="relative z-10 bg-white">
                  <StageIcon status={stage.status} />
                </div>

                {/* Content */}
                <div className={`flex-1 rounded-lg border p-4 ${stage.status === 'blocked' ? 'border-red-200 bg-red-50' : stage.status === 'at_risk' ? 'border-amber-200 bg-amber-50' : 'border-slate-100 bg-slate-50'}`}>
                  <div className="flex items-start justify-between gap-2">
                    <div>
                      <div className="flex items-center gap-2">
                        <span className="text-xs font-medium text-slate-400">Stage {stage.order}</span>
                        <span className="font-semibold text-slate-800">{stage.name}</span>
                        {stage.hasBlocked && <span className="text-xs bg-red-100 text-red-700 px-1.5 py-0.5 rounded font-medium">BLOCKED</span>}
                        {stage.hasAtRisk && !stage.hasBlocked && <span className="text-xs bg-amber-100 text-amber-700 px-1.5 py-0.5 rounded font-medium">AT RISK</span>}
                      </div>
                      <div className="text-xs text-slate-500 mt-0.5">Owner: {stage.owner} · Due: {stage.dueDate}</div>
                    </div>
                    <div className="text-right shrink-0">
                      <div className="text-sm font-bold text-slate-800">{stage.pctComplete}%</div>
                      <div className="text-xs text-slate-400">{stage.completeTasks}/{stage.totalTasks} tasks</div>
                    </div>
                  </div>

                  {/* Progress bar */}
                  <div className="mt-3">
                    <div className="w-full bg-white/70 rounded-full h-1.5">
                      <div
                        className={`h-1.5 rounded-full transition-all ${
                          stage.status === 'complete' ? 'bg-emerald-500' :
                          stage.status === 'blocked'  ? 'bg-red-500' :
                          stage.status === 'at_risk'  ? 'bg-amber-500' :
                          stage.status === 'in_progress' ? 'bg-blue-500' : 'bg-slate-200'
                        }`}
                        style={{ width: `${stage.pctComplete}%` }}
                      />
                    </div>
                  </div>

                  {/* Sub-tasks (if any flagged) */}
                  {stageTasks.length > 0 && (
                    <div className="mt-3 space-y-1">
                      {stageTasks.map(t => (
                        <div key={t.id} className="flex items-center justify-between text-xs">
                          <span className="text-slate-600">↳ {t.taskName}</span>
                          <div className="flex items-center gap-2">
                            <span className="text-slate-400">{t.owner}</span>
                            <span className={`inline-flex items-center px-1.5 py-0.5 rounded border text-xs font-medium ${statusBg(t.status)}`}>
                              {t.status.replace('_', ' ')}
                            </span>
                          </div>
                        </div>
                      ))}
                    </div>
                  )}
                </div>
              </div>
            );
          })}
        </div>
      </div>
    </div>
  );
}

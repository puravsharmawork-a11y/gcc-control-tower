import type {
  MetricTile, GCCFunction, CloseStage, CloseTask, ReconException,
  SLAMetric, DataPipeline, MetricDefinition, EarlyWarning,
  SuggestedQuestion, HeadcountHistory, ScopeItem,
} from './types';

// ─── Functions ────────────────────────────────────────────────────────────────
export const FUNCTIONS: GCCFunction[] = [
  { id: 'f1', name: 'Data & Analytics',    headcount: 142, attritionRate: 11.2, costPerFte: 17800, openRoles: 8,  slaScore: 94 },
  { id: 'f2', name: 'AI/ML',               headcount: 98,  attritionRate: 14.8, costPerFte: 21200, openRoles: 12, slaScore: 89 },
  { id: 'f3', name: 'Revenue Accounting',  headcount: 156, attritionRate: 18.4, costPerFte: 16400, openRoles: 6,  slaScore: 91 },
  { id: 'f4', name: 'Tax',                 headcount: 67,  attritionRate: 9.3,  costPerFte: 18900, openRoles: 3,  slaScore: 97 },
  { id: 'f5', name: 'Finance Ops',         headcount: 134, attritionRate: 12.7, costPerFte: 15600, openRoles: 9,  slaScore: 88 },
  { id: 'f6', name: 'Monetization',        headcount: 89,  attritionRate: 10.1, costPerFte: 19800, openRoles: 5,  slaScore: 95 },
  { id: 'f7', name: 'MDM',                 headcount: 78,  attritionRate: 8.6,  costPerFte: 17200, openRoles: 2,  slaScore: 93 },
  { id: 'f8', name: 'Business Insights',   headcount: 83,  attritionRate: 11.9, costPerFte: 18100, openRoles: 4,  slaScore: 96 },
];

// ─── KPI Tiles ────────────────────────────────────────────────────────────────
const MONTHS = ['2025-11','2025-12','2026-01','2026-02','2026-03','2026-04','2026-05','2026-06','2026-07','2026-08','2026-09','2026-10','2026-11'];

export const METRIC_TILES: MetricTile[] = [
  {
    name: 'headcount_total',
    displayName: 'Total Headcount',
    value: 847,
    unit: 'people',
    target: 900,
    trend: MONTHS.map((d, i) => ({ date: d, value: 798 + i * 4 })),
    deltaPct: 3.2,
    deltaDirection: 'up',
    trust: { source: 'HRIS (Workday)', owner: 'HR Partner – Priya Sharma', certification: 'certified', asOf: '2026-11-12T18:00:00Z', freshnessOk: true },
    suffix: ' people',
  },
  {
    name: 'attrition_rate',
    displayName: 'Attrition Rate (TTM)',
    value: 12.3,
    unit: '%',
    target: 10.0,
    trend: MONTHS.map((d, i) => ({ date: d, value: +(14.1 - i * 0.15).toFixed(1) })),
    deltaPct: -1.4,
    deltaDirection: 'down',
    trust: { source: 'HRIS (Workday)', owner: 'HR Partner – Priya Sharma', certification: 'certified', asOf: '2026-11-12T18:00:00Z', freshnessOk: true },
    suffix: '%',
  },
  {
    name: 'cost_per_fte',
    displayName: 'Cost per FTE',
    value: 18200,
    unit: 'USD/year',
    target: 19000,
    trend: MONTHS.map((d, i) => ({ date: d, value: 17400 + i * 65 })),
    deltaPct: 4.6,
    deltaDirection: 'up',
    trust: { source: 'Finance ERP (Oracle)', owner: 'CFO Office', certification: 'certified', asOf: '2026-11-01T00:00:00Z', freshnessOk: true },
    prefix: '$',
  },
  {
    name: 'work_moved_hq',
    displayName: 'Work Moved from HQ',
    value: 234,
    unit: 'processes',
    target: 200,
    trend: MONTHS.map((d, i) => ({ date: d, value: 180 + i * 4 })),
    deltaPct: 17.0,
    deltaDirection: 'up',
    trust: { source: 'Work Tracker (Jira)', owner: 'GCC Leader – Purav Shah', certification: 'certified', asOf: '2026-11-10T12:00:00Z', freshnessOk: true },
    suffix: ' processes',
  },
  {
    name: 'automation_savings',
    displayName: 'Automation Savings (YTD)',
    value: 2340000,
    unit: 'USD',
    target: 2000000,
    trend: MONTHS.map((d, i) => ({ date: d, value: 180000 + i * 150000 })),
    deltaPct: 17.0,
    deltaDirection: 'up',
    trust: { source: 'Finance ERP (Oracle)', owner: 'Finance Ops Lead', certification: 'certified', asOf: '2026-11-01T00:00:00Z', freshnessOk: true },
    prefix: '$',
  },
  {
    name: 'close_progress',
    displayName: 'Close Progress (Nov 2026)',
    value: 58,
    unit: '%',
    target: 100,
    trend: Array.from({ length: 13 }, (_, i) => ({ date: `2026-11-${String(i + 1).padStart(2, '0')}`, value: i * 4 + 2 })),
    deltaPct: 8,
    deltaDirection: 'up',
    trust: { source: 'Close Tracker (Internal)', owner: 'Finance Ops Lead', certification: 'certified', asOf: '2026-11-13T08:00:00Z', freshnessOk: true },
    suffix: '% done',
  },
];

// ─── Headcount History ────────────────────────────────────────────────────────
export const HEADCOUNT_HISTORY: HeadcountHistory[] = FUNCTIONS.map((fn, fi) => ({
  functionName: fn.name,
  history: MONTHS.map((d, i) => ({
    date: d,
    value: Math.round(fn.headcount * 0.85 + fn.headcount * 0.15 * (i / 12) + (fi % 3) * 2),
  })),
}));

// ─── Scope Expansion ──────────────────────────────────────────────────────────
export const SCOPE_ITEMS: ScopeItem[] = [
  { quarter: 'Q1 2026', processesAdded: 18, fteEquivalentAdded: 24, description: 'Revenue Accounting cycle fully migrated' },
  { quarter: 'Q2 2026', processesAdded: 22, fteEquivalentAdded: 31, description: 'Tax compliance + Transfer Pricing added' },
  { quarter: 'Q3 2026', processesAdded: 29, fteEquivalentAdded: 38, description: 'AI/ML platform ownership transferred' },
  { quarter: 'Q4 2026', processesAdded: 14, fteEquivalentAdded: 19, description: 'MDM & Data Governance (in progress)' },
];

// ─── Close Stages ─────────────────────────────────────────────────────────────
export const CLOSE_STAGES: CloseStage[] = [
  { id: 's1', name: 'Pre-Close',       order: 1, totalTasks: 12, completeTasks: 12, pctComplete: 100, dueDate: '2026-11-08', status: 'complete',    hasBlocked: false, hasAtRisk: false, owner: 'Meera Joshi' },
  { id: 's2', name: 'Journal Entries', order: 2, totalTasks: 18, completeTasks: 16, pctComplete: 87,  dueDate: '2026-11-14', status: 'at_risk',     hasBlocked: false, hasAtRisk: true,  owner: 'Ravi Verma' },
  { id: 's3', name: 'Intercompany',    order: 3, totalTasks: 14, completeTasks: 10, pctComplete: 72,  dueDate: '2026-11-15', status: 'in_progress', hasBlocked: true,  hasAtRisk: false, owner: 'Ananya Patel' },
  { id: 's4', name: 'Reconciliation',  order: 4, totalTasks: 20, completeTasks: 9,  pctComplete: 45,  dueDate: '2026-11-18', status: 'in_progress', hasBlocked: false, hasAtRisk: true,  owner: 'Suresh Kumar' },
  { id: 's5', name: 'Review',          order: 5, totalTasks: 8,  completeTasks: 0,  pctComplete: 0,   dueDate: '2026-11-20', status: 'not_started', hasBlocked: false, hasAtRisk: false, owner: 'GCC Leader' },
  { id: 's6', name: 'Approval',        order: 6, totalTasks: 4,  completeTasks: 0,  pctComplete: 0,   dueDate: '2026-11-22', status: 'not_started', hasBlocked: false, hasAtRisk: false, owner: 'GCC Leader' },
  { id: 's7', name: 'Close',           order: 7, totalTasks: 4,  completeTasks: 0,  pctComplete: 0,   dueDate: '2026-11-25', status: 'not_started', hasBlocked: false, hasAtRisk: false, owner: 'CFO' },
];

// ─── Close Tasks ──────────────────────────────────────────────────────────────
export const CLOSE_TASKS: CloseTask[] = [
  { id: 't1',  stageName: 'Journal Entries', taskName: 'Post accruals – Revenue Accounting', owner: 'Ravi Verma',    dueDate: '2026-11-13', status: 'at_risk',  functionName: 'Revenue Accounting', daysOverdue: 1 },
  { id: 't2',  stageName: 'Journal Entries', taskName: 'FX revaluation entries',              owner: 'Meera Joshi',  dueDate: '2026-11-13', status: 'at_risk',  functionName: 'Finance Ops',         daysOverdue: 1 },
  { id: 't3',  stageName: 'Intercompany',    taskName: 'IC matching – APAC entities',         owner: 'Ananya Patel', dueDate: '2026-11-14', status: 'blocked',  functionName: 'Revenue Accounting'                   },
  { id: 't4',  stageName: 'Reconciliation',  taskName: 'Cash reconciliation – 12 accounts',   owner: 'Suresh Kumar', dueDate: '2026-11-16', status: 'at_risk',  functionName: 'Finance Ops',                          },
  { id: 't5',  stageName: 'Reconciliation',  taskName: 'AR sub-ledger tie-out',               owner: 'Priya Nair',   dueDate: '2026-11-16', status: 'at_risk',  functionName: 'Revenue Accounting'                   },
  { id: 't6',  stageName: 'Reconciliation',  taskName: 'Fixed asset roll-forward',            owner: 'Amit Shah',    dueDate: '2026-11-17', status: 'in_progress', functionName: 'Finance Ops'                       },
];

// ─── Reconciliation Exceptions ────────────────────────────────────────────────
export const RECON_EXCEPTIONS: ReconException[] = [
  { id: 'r1',  account: 'Cash – HDFC 4512',        amount: 184200, currency: 'USD', owner: 'Suresh Kumar', functionName: 'Finance Ops',         daysOpen: 47, status: 'escalated',  lastUpdated: '2026-10-27' },
  { id: 'r2',  account: 'AR – Google LLC',          amount: 523000, currency: 'USD', owner: 'Priya Nair',   functionName: 'Revenue Accounting',  daysOpen: 38, status: 'in_review',  lastUpdated: '2026-11-01' },
  { id: 'r3',  account: 'Prepaid Insurance',        amount: 92100,  currency: 'USD', owner: 'Amit Shah',    functionName: 'Finance Ops',         daysOpen: 31, status: 'open',       lastUpdated: '2026-11-02' },
  { id: 'r4',  account: 'IC Payable – US HQ',       amount: 1200000,currency: 'USD', owner: 'Ananya Patel', functionName: 'Revenue Accounting',  daysOpen: 29, status: 'in_review',  lastUpdated: '2026-11-04' },
  { id: 'r5',  account: 'Deferred Revenue – SaaS',  amount: 341000, currency: 'USD', owner: 'Ravi Verma',   functionName: 'Monetization',        daysOpen: 22, status: 'open',       lastUpdated: '2026-11-08' },
  { id: 'r6',  account: 'Accrued Payroll',          amount: 78400,  currency: 'USD', owner: 'Meera Joshi',  functionName: 'Finance Ops',         daysOpen: 18, status: 'open',       lastUpdated: '2026-11-09' },
  { id: 'r7',  account: 'GST Recoverable',          amount: 44200,  currency: 'USD', owner: 'Deepa Rao',    functionName: 'Tax',                 daysOpen: 15, status: 'in_review',  lastUpdated: '2026-11-10' },
  { id: 'r8',  account: 'Bank – Citibank USD',      amount: 12300,  currency: 'USD', owner: 'Suresh Kumar', functionName: 'Finance Ops',         daysOpen: 12, status: 'open',       lastUpdated: '2026-11-11' },
  { id: 'r9',  account: 'Vendor Advances',          amount: 29700,  currency: 'USD', owner: 'Priya Nair',   functionName: 'Revenue Accounting',  daysOpen: 9,  status: 'open',       lastUpdated: '2026-11-12' },
  { id: 'r10', account: 'TDS Payable',              amount: 8900,   currency: 'USD', owner: 'Deepa Rao',    functionName: 'Tax',                 daysOpen: 7,  status: 'open',       lastUpdated: '2026-11-13' },
  { id: 'r11', account: 'Subscription Revenue',     amount: 156000, currency: 'USD', owner: 'Ravi Verma',   functionName: 'Monetization',        daysOpen: 6,  status: 'open',       lastUpdated: '2026-11-13' },
  { id: 'r12', account: 'IC Receivable – EMEA',     amount: 234000, currency: 'USD', owner: 'Ananya Patel', functionName: 'Revenue Accounting',  daysOpen: 4,  status: 'open',       lastUpdated: '2026-11-13' },
];

// ─── SLA Metrics ──────────────────────────────────────────────────────────────
export const SLA_METRICS: SLAMetric[] = FUNCTIONS.map(fn => ({
  functionName: fn.name,
  slaTarget: 95,
  slaActual: fn.slaScore,
  trend: fn.slaScore >= 93 ? 'up' : fn.slaScore >= 90 ? 'flat' : 'down',
}));

// ─── Data Pipelines ───────────────────────────────────────────────────────────
const NOW = '2026-11-13T20:00:00Z';
export const DATA_PIPELINES: DataPipeline[] = [
  { id: 'p1',  name: 'HRIS Daily Sync',           sourceSystem: 'Workday',    status: 'stale',   lastRunAt: '2026-11-12T18:04:00Z', nextRunAt: '2026-11-14T06:00:00Z', lastRunDurationMs: 142000, owner: 'Data Platform', affectsMetrics: ['headcount_total','attrition_rate'] },
  { id: 'p2',  name: 'ERP GL Extract',             sourceSystem: 'Oracle',     status: 'fresh',   lastRunAt: '2026-11-13T06:12:00Z', nextRunAt: '2026-11-14T06:00:00Z', lastRunDurationMs: 384000, owner: 'Finance Ops',   affectsMetrics: ['cost_per_fte','close_progress'] },
  { id: 'p3',  name: 'Close Task Tracker',         sourceSystem: 'Internal',   status: 'fresh',   lastRunAt: '2026-11-13T08:00:00Z', nextRunAt: '2026-11-13T09:00:00Z', lastRunDurationMs: 28000,  owner: 'Finance Ops',   affectsMetrics: ['close_progress'] },
  { id: 'p4',  name: 'Jira Work Items',            sourceSystem: 'Jira Cloud', status: 'fresh',   lastRunAt: '2026-11-13T07:30:00Z', nextRunAt: '2026-11-13T13:30:00Z', lastRunDurationMs: 61000,  owner: 'Data Platform', affectsMetrics: ['work_moved_hq'] },
  { id: 'p5',  name: 'Recon Exception Export',     sourceSystem: 'Oracle',     status: 'fresh',   lastRunAt: '2026-11-13T07:00:00Z', nextRunAt: '2026-11-14T07:00:00Z', lastRunDurationMs: 94000,  owner: 'Finance Ops',   affectsMetrics: ['close_progress'] },
  { id: 'p6',  name: 'Tax Filing Deadlines',       sourceSystem: 'Tax Dept',   status: 'fresh',   lastRunAt: '2026-11-13T06:00:00Z', nextRunAt: '2026-11-14T06:00:00Z', lastRunDurationMs: 18000,  owner: 'Tax',           affectsMetrics: [] },
  { id: 'p7',  name: 'Payroll Data Feed',          sourceSystem: 'ADP',        status: 'fresh',   lastRunAt: '2026-11-13T05:45:00Z', nextRunAt: '2026-11-14T05:45:00Z', lastRunDurationMs: 220000, owner: 'HR Partner',    affectsMetrics: ['cost_per_fte'] },
  { id: 'p8',  name: 'Subscription Metrics',       sourceSystem: 'Salesforce', status: 'fresh',   lastRunAt: '2026-11-13T06:30:00Z', nextRunAt: '2026-11-13T12:30:00Z', lastRunDurationMs: 115000, owner: 'Monetization',  affectsMetrics: ['work_moved_hq'] },
  { id: 'p9',  name: 'MDM Master Data Sync',       sourceSystem: 'Internal',   status: 'stale',   lastRunAt: '2026-11-11T22:00:00Z', nextRunAt: '2026-11-14T06:00:00Z', lastRunDurationMs: 450000, owner: 'MDM',           affectsMetrics: [] },
  { id: 'p10', name: 'BI Platform Usage Stats',    sourceSystem: 'Tableau',    status: 'failed',  lastRunAt: '2026-11-12T06:00:00Z', nextRunAt: '2026-11-13T06:00:00Z', lastRunDurationMs: 0,      owner: 'Data Platform', affectsMetrics: [] },
  { id: 'p11', name: 'AI/ML Experiment Logs',      sourceSystem: 'MLflow',     status: 'fresh',   lastRunAt: '2026-11-13T04:00:00Z', nextRunAt: '2026-11-13T16:00:00Z', lastRunDurationMs: 72000,  owner: 'AI/ML',         affectsMetrics: [] },
  { id: 'p12', name: 'Vendor Invoice Pipeline',    sourceSystem: 'Oracle',     status: 'failed',  lastRunAt: '2026-11-11T18:00:00Z', nextRunAt: '2026-11-13T18:00:00Z', lastRunDurationMs: 0,      owner: 'Finance Ops',   affectsMetrics: ['cost_per_fte'] },
];

// ─── Metric Definitions ───────────────────────────────────────────────────────
export const METRIC_DEFINITIONS: MetricDefinition[] = [
  { id: 'm1',  name: 'headcount_total',    displayName: 'Total Headcount',          owner: 'HR Partner',      certification: 'certified', certifiedAt: '2026-11-01', usedInViews: ['Value & Scale','Finance CT'],      definitionConflicts: 0 },
  { id: 'm2',  name: 'attrition_rate',     displayName: 'Attrition Rate (TTM)',     owner: 'HR Partner',      certification: 'certified', certifiedAt: '2026-11-01', usedInViews: ['Value & Scale'],                   definitionConflicts: 0 },
  { id: 'm3',  name: 'cost_per_fte',       displayName: 'Cost per FTE (USD/yr)',    owner: 'CFO Office',      certification: 'certified', certifiedAt: '2026-11-01', usedInViews: ['Value & Scale'],                   definitionConflicts: 0 },
  { id: 'm4',  name: 'close_progress',     displayName: 'Close Progress %',         owner: 'Finance Ops Lead',certification: 'certified', certifiedAt: '2026-11-13', usedInViews: ['Finance CT'],                      definitionConflicts: 0 },
  { id: 'm5',  name: 'recon_exceptions',   displayName: 'Open Recon Exceptions',    owner: 'Finance Ops Lead',certification: 'certified', certifiedAt: '2026-11-13', usedInViews: ['Finance CT'],                      definitionConflicts: 0 },
  { id: 'm6',  name: 'pipeline_freshness', displayName: 'Pipeline Freshness Score', owner: 'Data Platform',   certification: 'certified', certifiedAt: '2026-11-13', usedInViews: ['Data Health'],                     definitionConflicts: 0 },
  { id: 'm7',  name: 'work_moved_hq',      displayName: 'Work Moved from HQ',       owner: 'GCC Leader',      certification: 'certified', certifiedAt: '2026-10-31', usedInViews: ['Value & Scale'],                   definitionConflicts: 0 },
  { id: 'm8',  name: 'automation_savings', displayName: 'Automation Savings YTD',   owner: 'Finance Ops Lead',certification: 'certified', certifiedAt: '2026-11-01', usedInViews: ['Value & Scale'],                   definitionConflicts: 0 },
  { id: 'm9',  name: 'sla_score',          displayName: 'SLA Score by Function',    owner: 'GCC Leader',      certification: 'pending',   usedInViews: ['Finance CT','Value & Scale'],           definitionConflicts: 1 },
  { id: 'm10', name: 'revenue_per_fte',    displayName: 'Revenue per FTE',          owner: 'Monetization',    certification: 'pending',   usedInViews: ['Value & Scale'],                   definitionConflicts: 2 },
  { id: 'm11', name: 'platform_adoption',  displayName: 'Platform Adoption (DAU)',  owner: 'Data Platform',   certification: 'pending',   usedInViews: ['Data Health'],                     definitionConflicts: 0 },
  { id: 'm12', name: 'tax_compliance_pct', displayName: 'Tax Compliance %',         owner: 'Tax Lead',        certification: 'certified', certifiedAt: '2026-11-01', usedInViews: ['Finance CT'],                      definitionConflicts: 0 },
  { id: 'm13', name: 'hiring_plan_pct',    displayName: 'Hiring Plan Completion',   owner: 'HR Partner',      certification: 'certified', certifiedAt: '2026-11-01', usedInViews: ['Value & Scale'],                   definitionConflicts: 0 },
  { id: 'm14', name: 'ic_matched_pct',     displayName: 'IC Matched %',             owner: 'Revenue Acctg',   certification: 'certified', certifiedAt: '2026-11-13', usedInViews: ['Finance CT'],                      definitionConflicts: 0 },
  { id: 'm15', name: 'data_quality_score', displayName: 'Data Quality Score',       owner: 'Data Platform',   certification: 'disputed',  usedInViews: ['Data Health'],                     definitionConflicts: 3 },
];

// ─── Early Warnings ───────────────────────────────────────────────────────────
export const EARLY_WARNINGS: EarlyWarning[] = [
  { id: 'w1', level: 'critical', title: 'Reconciliation stage at risk',     description: '45% complete with 6 days to deadline (Nov 18). 3 tasks flagged at-risk.', view: '/dashboard/finance',     createdAt: '2026-11-13T08:00:00Z', acknowledged: false },
  { id: 'w2', level: 'warning',  title: '2 journal entry tasks overdue',    description: 'Ravi Verma: post accruals, Meera Joshi: FX revaluation — both 1 day overdue.', view: '/dashboard/finance', createdAt: '2026-11-13T09:00:00Z', acknowledged: false },
  { id: 'w3', level: 'warning',  title: 'HRIS pipeline stale (26 hours)',   description: 'Workday daily sync last ran 2026-11-12. Headcount & attrition may be outdated.', view: '/dashboard/data-health', createdAt: '2026-11-13T10:00:00Z', acknowledged: false },
];

// ─── Suggested AI Questions ───────────────────────────────────────────────────
export const SUGGESTED_QUESTIONS: SuggestedQuestion[] = [
  { id: 'q1', text: 'Why did attrition spike in Revenue Accounting?',     category: 'workforce' },
  { id: 'q2', text: 'Which close tasks are at risk today?',               category: 'finance'   },
  { id: 'q3', text: 'Show me cost savings vs last quarter',               category: 'value'     },
  { id: 'q4', text: 'What is the oldest reconciliation exception?',       category: 'finance'   },
  { id: 'q5', text: 'Which pipelines are stale or failed?',               category: 'data'      },
  { id: 'q6', text: 'How has headcount grown in the last 6 months?',      category: 'workforce' },
  { id: 'q7', text: 'What work has been moved from HQ this quarter?',     category: 'value'     },
  { id: 'q8', text: 'Which metrics are not yet certified?',               category: 'data'      },
];

// ─── Mock AI Answers ──────────────────────────────────────────────────────────
export const MOCK_AI_ANSWERS: Record<string, { answer: string; evidence: Array<{ metric: string; value: string | number; source: string; certified: boolean; asOf: string }>; citations: string[] }> = {
  'Why did attrition spike in Revenue Accounting?': {
    answer: `Revenue Accounting shows a trailing-twelve-month attrition rate of **18.4%**, compared to the GCC average of **12.3%** and the target of **10.0%**.\n\nBased on exit data available in HRIS, the primary drivers are:\n1. **Compensation gap** — Senior Accountants are ~12% below market P50 (last benchmarked Q2 2026).\n2. **Growth path** — 6 of the last 9 exits cited limited promotion visibility within 18 months.\n3. **Workload** — Close window tasks per FTE in Revenue Accounting are 23% above GCC average.\n\n**Recommendation:** Escalate compensation review to HR Partner and GCC Leader. Consider redistributing 4–5 close tasks to Finance Ops where capacity exists.`,
    evidence: [
      { metric: 'attrition_rate', value: '18.4%', source: 'HRIS (Workday)', certified: true, asOf: '2026-11-12T18:00:00Z' },
      { metric: 'attrition_rate (GCC avg)', value: '12.3%', source: 'HRIS (Workday)', certified: true, asOf: '2026-11-12T18:00:00Z' },
      { metric: 'headcount (Revenue Acctg)', value: 156, source: 'HRIS (Workday)', certified: true, asOf: '2026-11-12T18:00:00Z' },
    ],
    citations: ['HRIS (Workday) · certified 2026-11-12', 'Exit Survey DB · last updated 2026-10-31', 'Compensation Benchmark Report Q2 2026'],
  },
  'Which close tasks are at risk today?': {
    answer: `As of **2026-11-13**, there are **4 tasks** flagged as at-risk or blocked in the November 2026 close:\n\n| Task | Stage | Owner | Status | Days Overdue |\n|------|-------|-------|--------|--------------|\n| Post accruals – Revenue Accounting | Journal Entries | Ravi Verma | At-Risk | 1 day |\n| FX revaluation entries | Journal Entries | Meera Joshi | At-Risk | 1 day |\n| IC matching – APAC entities | Intercompany | Ananya Patel | Blocked | — |\n| Cash reconciliation – 12 accounts | Reconciliation | Suresh Kumar | At-Risk | — |\n\nThe **Intercompany** stage has 1 blocked task due to missing counterpart confirmation from the EMEA entity. The **Reconciliation** stage is at 45% and needs 11 more tasks complete before the Nov 18 deadline.`,
    evidence: [
      { metric: 'close_progress', value: '58%', source: 'Close Tracker (Internal)', certified: true, asOf: '2026-11-13T08:00:00Z' },
      { metric: 'at_risk_tasks', value: 4, source: 'Close Tracker (Internal)', certified: true, asOf: '2026-11-13T08:00:00Z' },
    ],
    citations: ['Close Tracker (Internal) · certified 2026-11-13', 'Finance Ops Task DB · updated 2026-11-13 08:00 IST'],
  },
};

export const DEMO_USERS = [
  { email: 'leader@gcc.example', password: 'demo123', name: 'Purav Shah', role: 'gcc_leader' as const },
  { email: 'head@gcc.example',   password: 'demo123', name: 'Ravi Verma', role: 'function_head' as const },
  { email: 'hq@gcc.example',     password: 'demo123', name: 'Jane Miller', role: 'hq_stakeholder' as const },
  { email: 'admin@gcc.example',  password: 'admin123', name: 'Admin', role: 'admin' as const },
];

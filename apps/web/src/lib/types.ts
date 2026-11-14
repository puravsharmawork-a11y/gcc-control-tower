// ─── Core domain types ───────────────────────────────────────────────────────

export type Role = 'admin' | 'gcc_leader' | 'function_head' | 'hq_stakeholder';
export type Certification = 'certified' | 'pending' | 'disputed';
export type CloseStatus = 'complete' | 'in_progress' | 'at_risk' | 'blocked' | 'not_started';
export type PipelineStatus = 'fresh' | 'stale' | 'failed' | 'running';
export type DeltaDirection = 'up' | 'down' | 'flat';
export type WarningLevel = 'critical' | 'warning' | 'info';

export interface User {
  id: string;
  email: string;
  name: string;
  role: Role;
  function?: string;
  avatarUrl?: string;
  token?: string;
}

export interface TrustMeta {
  source: string;
  owner: string;
  certification: Certification;
  asOf: string; // ISO string
  freshnessOk: boolean;
}

export interface TrendPoint {
  date: string; // "2026-10"
  value: number;
}

export interface MetricTile {
  name: string;
  displayName: string;
  value: number;
  unit: string;
  target?: number;
  trend: TrendPoint[];
  deltaPct: number;
  deltaDirection: DeltaDirection;
  trust: TrustMeta;
  prefix?: string;
  suffix?: string;
}

// ─── GCC Value & Scale ────────────────────────────────────────────────────────

export interface GCCFunction {
  id: string;
  name: string;
  headcount: number;
  attritionRate: number;
  costPerFte: number;
  openRoles: number;
  slaScore: number;
}

export interface HeadcountHistory {
  functionName: string;
  history: TrendPoint[];
}

export interface ScopeItem {
  quarter: string;
  processesAdded: number;
  fteEquivalentAdded: number;
  description: string;
}

// ─── Finance Control Tower ────────────────────────────────────────────────────

export interface CloseStage {
  id: string;
  name: string;
  order: number;
  totalTasks: number;
  completeTasks: number;
  pctComplete: number;
  dueDate: string;
  status: CloseStatus;
  hasBlocked: boolean;
  hasAtRisk: boolean;
  owner: string;
}

export interface CloseTask {
  id: string;
  stageName: string;
  taskName: string;
  owner: string;
  dueDate: string;
  status: CloseStatus;
  functionName: string;
  daysOverdue?: number;
}

export interface ReconException {
  id: string;
  account: string;
  amount: number;
  currency: string;
  owner: string;
  functionName: string;
  daysOpen: number;
  status: 'open' | 'in_review' | 'escalated';
  lastUpdated: string;
}

export interface SLAMetric {
  functionName: string;
  slaTarget: number;
  slaActual: number;
  trend: 'up' | 'down' | 'flat';
}

// ─── Data Platform Health & Trust ─────────────────────────────────────────────

export interface DataPipeline {
  id: string;
  name: string;
  sourceSystem: string;
  status: PipelineStatus;
  lastRunAt: string;
  nextRunAt: string;
  lastRunDurationMs: number;
  owner: string;
  affectsMetrics: string[];
}

export interface MetricDefinition {
  id: string;
  name: string;
  displayName: string;
  owner: string;
  certification: Certification;
  certifiedAt?: string;
  usedInViews: string[];
  definitionConflicts: number;
}

// ─── Ask AI ───────────────────────────────────────────────────────────────────

export interface Evidence {
  metric: string;
  value: number | string;
  source: string;
  certified: boolean;
  asOf: string;
}

export interface ChatMessage {
  id: string;
  role: 'user' | 'assistant';
  content: string;
  timestamp: string;
  evidence?: Evidence[];
  citations?: string[];
  isLoading?: boolean;
}

export interface SuggestedQuestion {
  id: string;
  text: string;
  category: 'finance' | 'workforce' | 'data' | 'value';
}

// ─── Early Warnings ───────────────────────────────────────────────────────────

export interface EarlyWarning {
  id: string;
  level: WarningLevel;
  title: string;
  description: string;
  view: string;
  createdAt: string;
  acknowledged: boolean;
}

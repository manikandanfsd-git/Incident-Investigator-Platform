export type IncidentSeverity = "CRITICAL" | "HIGH" | "MEDIUM" | "LOW";

export interface IncidentInfo {
  title: string;
  description: string | null;
  sourceFiles: string[];
  totalLogEntries: number;
  timeRangeStart: string | null;
  timeRangeEnd: string | null;
  servicesSeen: string[];
}

export interface TimelineEntry {
  timestamp: string;
  event: string;
  service: string | null;
  severity: string | null;
}

export interface RootCause {
  summary: string;
  explanation: string;
  contributingFactors: string[];
}

export interface EvidenceItem {
  description: string;
  source: string;
  timestamp: string | null;
  snippet: string;
}

export interface InvestigationReport {
  summary: string;
  severity: IncidentSeverity;
  confidence: number;
  timeline: TimelineEntry[];
  rootCause: RootCause;
  evidence: EvidenceItem[];
  affectedServices: string[];
  businessImpact: string;
  immediateActions: string[];
  longTermRecommendations: string[];
  preventiveMeasures: string[];
  postmortem: string;
}

/**
 * Deterministic counts and timings from the investigation run. Optional on this
 * type (though the backend always sends it) so a pre-upgrade InvestigateResponse
 * cached in sessionStorage from before this field existed doesn't crash /result —
 * metric cards degrade to "—" rather than the page failing to render.
 */
export interface InvestigationMetrics {
  filesUploaded: number;
  logEntries: number;
  totalCriticalEvents: number;
  errorCount: number;
  warningCount: number;
  exceptionCount: number;
  severityCounts: Record<string, number>;
  criticalEventTypeCounts: Record<string, number>;
  aiProcessingSeconds: number;
  investigationDurationSeconds: number;
}

export interface InvestigateResponse {
  incident: IncidentInfo;
  report: InvestigationReport;
  generatedAt: string;
  modelUsed: string;
  investigationId?: string;
  metrics?: InvestigationMetrics;
  aiUsage?: AIUsage | null;
}

export interface AIUsage {
  promptTokens: number | null;
  completionTokens: number | null;
  totalTokens: number | null;
  cachedTokens: number | null;
  cost: number | null;
}

export interface ApiErrorResponse {
  error: string;
  detail: string;
  requestId?: string | null;
}

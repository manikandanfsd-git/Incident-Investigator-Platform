import {
  AlertTriangle,
  Bug,
  Clock,
  Cpu,
  Coins,
  FileSearch,
  FileText,
  Files,
  Gauge,
  ListChecks,
  Network,
  Siren,
  Timer,
  XCircle,
  type LucideIcon,
} from "lucide-react";

import { formatCount, formatDateTime, formatDuration, formatPercent } from "@/lib/format";
import { SEVERITY_CONFIG } from "@/lib/severity";
import type { InvestigateResponse } from "@/types/investigation";

export interface MetricItem {
  key: string;
  label: string;
  value: string;
  icon: LucideIcon;
}

/**
 * The "Additional Metadata" row: duration, timing, model, and headline
 * investigation stats. Fields backed by `result.metrics` degrade to "—" on a
 * pre-upgrade cached result where that field doesn't exist yet.
 */
export function buildMetadataItems(result: InvestigateResponse): MetricItem[] {
  const { report, metrics } = result;

  return [
    {
      key: "duration",
      label: "Investigation Duration",
      value: formatDuration(metrics?.investigationDurationSeconds),
      icon: Timer,
    },
    {
      key: "time",
      label: "Investigation Time",
      value: formatDateTime(result.generatedAt),
      icon: Clock,
    },
    { key: "model", label: "Model Used", value: result.modelUsed, icon: Cpu },
    {
      key: "evidenceSources",
      label: "Evidence Sources",
      value: formatCount(report.evidence.length),
      icon: FileSearch,
    },
    {
      key: "criticalEvents",
      label: "Total Critical Events",
      value: formatCount(metrics?.totalCriticalEvents),
      icon: AlertTriangle,
    },
    {
      key: "confidence",
      label: "Confidence Score",
      value: formatPercent(report.confidence),
      icon: Gauge,
    },
    {
      key: "severity",
      label: "Incident Severity",
      value: SEVERITY_CONFIG[report.severity].label,
      icon: Siren,
    },
  ];
}

/**
 * The "Investigation Metrics" grid. Files/Log Entries/Timeline Events/Services
 * are derivable straight from the response body and stay accurate even without
 * `metrics`; the severity/type breakdown and AI timing only exist in `metrics`
 * (they come from data the deterministic pipeline computes and discards today),
 * so those four show "—" on a pre-upgrade cached result rather than a wrong number.
 */
export function buildInvestigationMetricsItems(result: InvestigateResponse): MetricItem[] {
  const { incident, report, metrics } = result;

  return [
    {
      key: "filesUploaded",
      label: "Files Uploaded",
      value: formatCount(metrics?.filesUploaded ?? incident.sourceFiles.length),
      icon: Files,
    },
    {
      key: "logEntries",
      label: "Log Entries",
      value: formatCount(metrics?.logEntries ?? incident.totalLogEntries),
      icon: FileText,
    },
    {
      key: "timelineEvents",
      label: "Timeline Events",
      value: formatCount(report.timeline.length),
      icon: ListChecks,
    },
    {
      key: "criticalErrors",
      label: "Critical Errors",
      value: formatCount(metrics?.errorCount),
      icon: XCircle,
    },
    {
      key: "warnings",
      label: "Warnings",
      value: formatCount(metrics?.warningCount),
      icon: AlertTriangle,
    },
    {
      key: "exceptions",
      label: "Exceptions",
      value: formatCount(metrics?.exceptionCount),
      icon: Bug,
    },
    {
      key: "servicesImpacted",
      label: "Services Impacted",
      value: formatCount(report.affectedServices.length),
      icon: Network,
    },
    {
      key: "aiProcessingTime",
      label: "AI Processing Time",
      value: formatDuration(metrics?.aiProcessingSeconds),
      icon: Cpu,
    },
  ];
}

export function buildAIUsageItems(result: InvestigateResponse): MetricItem[] {
  const usage = result.aiUsage;
  return [
    { key: "inputTokens", label: "Input Tokens", value: formatCount(usage?.promptTokens), icon: Cpu },
    { key: "outputTokens", label: "Output Tokens", value: formatCount(usage?.completionTokens), icon: Cpu },
    { key: "totalTokens", label: "Total Tokens", value: formatCount(usage?.totalTokens), icon: Cpu },
    {
      key: "aiCost",
      label: "Estimated Cost",
      value: usage?.cost == null ? "—" : `$${usage.cost.toFixed(6)}`,
      icon: Coins,
    },
  ];
}

import { AlertCircle, AlertTriangle, CheckCircle2, Siren, type LucideIcon } from "lucide-react";

import type { IncidentSeverity } from "@/types/investigation";

interface SeverityConfig {
  label: string;
  icon: LucideIcon;
  textClass: string;
  bgClass: string;
  borderClass: string;
  dotClass: string;
}

// Maps the 4 incident severity levels onto the fixed status palette
// (good/warning/serious/critical) — reserved colors, never reused for
// anything else, always paired with an icon + label (never color alone).
export const SEVERITY_CONFIG: Record<IncidentSeverity, SeverityConfig> = {
  CRITICAL: {
    label: "Critical",
    icon: Siren,
    textClass: "text-status-critical",
    bgClass: "bg-status-critical/10",
    borderClass: "border-status-critical/30",
    dotClass: "bg-status-critical",
  },
  HIGH: {
    label: "High",
    icon: AlertTriangle,
    textClass: "text-status-serious",
    bgClass: "bg-status-serious/10",
    borderClass: "border-status-serious/30",
    dotClass: "bg-status-serious",
  },
  MEDIUM: {
    label: "Medium",
    icon: AlertCircle,
    textClass: "text-status-warning",
    bgClass: "bg-status-warning/10",
    borderClass: "border-status-warning/30",
    dotClass: "bg-status-warning",
  },
  LOW: {
    label: "Low",
    icon: CheckCircle2,
    textClass: "text-status-good",
    bgClass: "bg-status-good/10",
    borderClass: "border-status-good/30",
    dotClass: "bg-status-good",
  },
};

interface ConfidenceBand {
  label: string;
  icon: LucideIcon;
  textClass: string;
  bgClass: string;
  borderClass: string;
  fillClass: string;
}

export function getConfidenceBand(confidence: number): ConfidenceBand {
  if (confidence >= 0.75) {
    return {
      label: "High confidence",
      icon: CheckCircle2,
      textClass: "text-status-good",
      bgClass: "bg-status-good/10",
      borderClass: "border-status-good/30",
      fillClass: "bg-status-good",
    };
  }
  if (confidence >= 0.5) {
    return {
      label: "Moderate confidence",
      icon: AlertCircle,
      textClass: "text-status-warning",
      bgClass: "bg-status-warning/10",
      borderClass: "border-status-warning/30",
      fillClass: "bg-status-warning",
    };
  }
  return {
    label: "Low confidence",
    icon: AlertTriangle,
    textClass: "text-status-critical",
    bgClass: "bg-status-critical/10",
    borderClass: "border-status-critical/30",
    fillClass: "bg-status-critical",
  };
}

const LOG_SEVERITY_DOT_CLASS: Record<string, string> = {
  FATAL: "bg-status-critical",
  ERROR: "bg-status-critical",
  WARN: "bg-status-warning",
  WARNING: "bg-status-warning",
  INFO: "bg-status-good",
  DEBUG: "bg-muted-foreground",
  TRACE: "bg-muted-foreground",
};

export function getLogSeverityDotClass(severity: string | null | undefined): string {
  if (!severity) return "bg-muted-foreground";
  return LOG_SEVERITY_DOT_CLASS[severity.toUpperCase()] ?? "bg-muted-foreground";
}

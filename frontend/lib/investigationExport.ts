import { slugify } from "@/lib/download";
import { formatDateTime } from "@/lib/format";
import type { EvidenceItem, InvestigateResponse, TimelineEntry } from "@/types/investigation";

export function investigationFilenameBase(result: InvestigateResponse): string {
  const datePart = result.generatedAt.slice(0, 10);
  return `${slugify(result.incident.title)}-${datePart}`;
}

export function buildInvestigationJson(result: InvestigateResponse): string {
  return JSON.stringify(result, null, 2);
}

/**
 * Format-specific rendering rules. Markdown and plain text share the same section
 * structure and content — only headings, the timeline's bullet/dash style, and
 * evidence-snippet wrapping differ, so those are the only things parameterized.
 */
interface ExportFormat {
  heading: (title: string) => string;
  timelineLine: (entry: TimelineEntry) => string;
  evidenceSnippet: (snippet: string) => string;
}

const MARKDOWN_FORMAT: ExportFormat = {
  heading: (title) => `## ${title}`,
  timelineLine: (entry) =>
    `- ${entry.timestamp}${entry.service ? ` [${entry.service}]` : ""}${entry.severity ? ` (${entry.severity})` : ""} — ${entry.event}`,
  evidenceSnippet: (snippet) => `\`${snippet}\``,
};

const TEXT_FORMAT: ExportFormat = {
  heading: (title) => `${title.toUpperCase()}\n${"-".repeat(title.length)}`,
  timelineLine: (entry) =>
    `${entry.timestamp}${entry.service ? ` [${entry.service}]` : ""}${entry.severity ? ` (${entry.severity})` : ""} - ${entry.event}`,
  evidenceSnippet: (snippet) => snippet,
};

function buildSections(result: InvestigateResponse, format: ExportFormat): string[] {
  const { report } = result;

  const sections: [title: string, lines: string[]][] = [
    ["Executive Summary", [report.summary]],
    ["Timeline", formatTimeline(report.timeline, format)],
    ["Root Cause", formatRootCause(report)],
    ["Supporting Evidence", formatEvidence(report.evidence, format)],
    ["Business Impact", [report.businessImpact]],
    ["Immediate Actions", bulletsOrNone(report.immediateActions)],
    ["Long-Term Recommendations", bulletsOrNone(report.longTermRecommendations)],
    ["Preventive Measures", bulletsOrNone(report.preventiveMeasures)],
    ["Postmortem", [report.postmortem]],
  ];

  return sections.map(([title, lines]) => [format.heading(title), ...lines].join("\n"));
}

function formatTimeline(timeline: TimelineEntry[], format: ExportFormat): string[] {
  if (!timeline.length) return ["No timeline entries were established."];
  return timeline.map(format.timelineLine);
}

function formatRootCause(report: InvestigateResponse["report"]): string[] {
  const { rootCause } = report;
  return [
    rootCause.summary,
    "",
    rootCause.explanation,
    ...(rootCause.contributingFactors.length
      ? ["", "Contributing Factors:", ...rootCause.contributingFactors.map((factor) => `- ${factor}`)]
      : []),
  ];
}

function formatEvidence(evidence: EvidenceItem[], format: ExportFormat): string[] {
  if (!evidence.length) return ["No supporting evidence was recorded."];
  return evidence.flatMap((item) => [
    `- ${item.description} (${item.source})`,
    `  ${format.evidenceSnippet(item.snippet)}`,
  ]);
}

function bulletsOrNone(items: string[]): string[] {
  return items.length ? items.map((item) => `- ${item}`) : ["None identified."];
}

export function buildInvestigationMarkdown(result: InvestigateResponse): string {
  const { incident, report } = result;
  const header = [
    `# ${incident.title}`,
    "",
    incident.description ?? "",
    "",
    `**Severity:** ${report.severity}  `,
    `**Confidence:** ${Math.round(report.confidence * 100)}%  `,
    `**Generated:** ${formatDateTime(result.generatedAt)}  `,
    `**Model:** ${result.modelUsed}`,
  ].join("\n");

  return [header, ...buildSections(result, MARKDOWN_FORMAT)].join("\n\n").trim() + "\n";
}

export function buildInvestigationText(result: InvestigateResponse): string {
  const { incident, report } = result;
  const header = [
    incident.title.toUpperCase(),
    "=".repeat(incident.title.length),
    "",
    incident.description ?? "",
    "",
    `Severity: ${report.severity}`,
    `Confidence: ${Math.round(report.confidence * 100)}%`,
    `Generated: ${formatDateTime(result.generatedAt)}`,
    `Model: ${result.modelUsed}`,
  ].join("\n");

  return [header, ...buildSections(result, TEXT_FORMAT)].join("\n\n").trim() + "\n";
}

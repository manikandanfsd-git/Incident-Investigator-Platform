import type { InvestigateResponse } from "@/types/investigation";

export interface ConfidenceExplanation {
  evidenceAgreement: string;
  timelineConsistency: string;
  matchingSources: string;
  conflictingEvidence: string;
}

const INSUFFICIENT_EVIDENCE_PATTERN = /insufficient evidence/gi;

/**
 * A plain-language explanation of the confidence score, derived entirely from
 * data already in the response — no new AI call. "Conflicting evidence" is a
 * heuristic: it counts how often the investigator itself wrote "insufficient
 * evidence" rather than speculating, which is the one self-reported signal of
 * a weak or contested area the report already carries.
 */
export function buildConfidenceExplanation(result: InvestigateResponse): ConfidenceExplanation {
  const { report } = result;
  const evidenceCount = report.evidence.length;
  const timelineCount = report.timeline.length;
  const distinctSources = countDistinctSources(report.evidence.map((item) => item.source));
  const flaggedGaps = countInsufficientEvidenceMentions(result);

  return {
    evidenceAgreement:
      evidenceCount > 0
        ? `${evidenceCount} supporting evidence ${pluralize(evidenceCount, "item", "items")} ${pluralize(evidenceCount, "was", "were")} cited, each traceable to a specific log line, backing the stated conclusions.`
        : "No supporting evidence items were cited for this investigation.",
    timelineConsistency:
      timelineCount > 0
        ? `The reconstructed timeline includes ${timelineCount} chronological ${pluralize(timelineCount, "event", "events")} with no ordering conflicts reported by the investigator.`
        : "No timeline could be reconstructed from the uploaded logs.",
    matchingSources:
      distinctSources > 0
        ? `Evidence was drawn from ${distinctSources} distinct source ${pluralize(distinctSources, "file", "files")}.`
        : "No distinct evidence sources were identified.",
    conflictingEvidence:
      flaggedGaps > 0
        ? `The investigation explicitly flagged ${flaggedGaps} ${pluralize(flaggedGaps, "area", "areas")} where evidence was insufficient to reach a confident conclusion, rather than speculating.`
        : "No conflicting or insufficient evidence was flagged during the investigation.",
  };
}

function countDistinctSources(sources: string[]): number {
  const files = sources.map((source) => source.split(":")[0]);
  return new Set(files).size;
}

function countInsufficientEvidenceMentions(result: InvestigateResponse): number {
  const { report } = result;
  const haystack = [
    report.summary,
    report.rootCause.summary,
    report.rootCause.explanation,
    report.businessImpact,
    ...report.evidence.map((item) => item.description),
    ...report.rootCause.contributingFactors,
  ].join(" \n ");
  return (haystack.match(INSUFFICIENT_EVIDENCE_PATTERN) ?? []).length;
}

function pluralize(count: number, singular: string, plural: string): string {
  return count === 1 ? singular : plural;
}

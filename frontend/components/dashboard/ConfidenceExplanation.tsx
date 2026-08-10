"use client";

import { useState } from "react";
import { ChevronDown, HelpCircle } from "lucide-react";

import { Card, CardContent } from "@/components/ui/card";
import { buildConfidenceExplanation } from "@/lib/confidence";
import { cn } from "@/lib/utils";
import type { InvestigateResponse } from "@/types/investigation";

/**
 * "Why this confidence?" — placed directly after the Executive Summary card
 * (which owns the Confidence Score meter) rather than added into it, so the
 * existing, already-working ExecutiveSummaryCard stays untouched.
 */
export function ConfidenceExplanation({ result }: { result: InvestigateResponse }) {
  const [expanded, setExpanded] = useState(false);
  const explanation = buildConfidenceExplanation(result);

  const rows = [
    { label: "Evidence agreement", value: explanation.evidenceAgreement },
    { label: "Timeline consistency", value: explanation.timelineConsistency },
    { label: "Number of matching sources", value: explanation.matchingSources },
    { label: "Conflicting evidence", value: explanation.conflictingEvidence },
  ];

  return (
    <Card>
      <button
        type="button"
        onClick={() => setExpanded((value) => !value)}
        aria-expanded={expanded}
        className="flex w-full items-center justify-between gap-2 p-6 text-left"
      >
        <span className="flex items-center gap-2 text-sm font-medium text-foreground">
          <HelpCircle className="h-4 w-4 text-muted-foreground" aria-hidden="true" />
          Why this confidence?
        </span>
        <ChevronDown
          className={cn("h-4 w-4 text-muted-foreground transition-transform", expanded && "rotate-180")}
          aria-hidden="true"
        />
      </button>

      {expanded && (
        <CardContent className="space-y-4 pt-0">
          {rows.map((row) => (
            <div key={row.label} className="space-y-1">
              <dt className="text-xs font-medium text-muted-foreground">{row.label}</dt>
              <dd className="text-sm text-foreground">{row.value}</dd>
            </div>
          ))}
        </CardContent>
      )}
    </Card>
  );
}

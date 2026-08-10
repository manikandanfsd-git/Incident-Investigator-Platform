"use client";

import { useEffect, useState } from "react";
import Link from "next/link";
import { ArrowLeft } from "lucide-react";

import { buttonVariants } from "@/components/ui/button";
import { ActionListCard } from "@/components/dashboard/ActionListCard";
import { BusinessImpactCard } from "@/components/dashboard/BusinessImpactCard";
import { CommunicationHub } from "@/components/dashboard/CommunicationHub";
import { ConfidenceExplanation } from "@/components/dashboard/ConfidenceExplanation";
import { EvidenceCard } from "@/components/dashboard/EvidenceCard";
import { ExecutiveSummaryCard } from "@/components/dashboard/ExecutiveSummaryCard";
import { ExportCenter } from "@/components/dashboard/ExportCenter";
import { IncidentInfoPanel } from "@/components/dashboard/IncidentInfoPanel";
import { IncidentSummaryCard } from "@/components/dashboard/IncidentSummaryCard";
import { InvestigationMetricsGrid } from "@/components/dashboard/InvestigationMetricsGrid";
import { MetadataRow } from "@/components/dashboard/MetadataRow";
import { PostmortemCard } from "@/components/dashboard/PostmortemCard";
import { RootCauseCard } from "@/components/dashboard/RootCauseCard";
import { TimelineCard } from "@/components/dashboard/TimelineCard";
import { INVESTIGATION_RESULT_STORAGE_KEY } from "@/lib/constants";
import { cn } from "@/lib/utils";
import type { InvestigateResponse } from "@/types/investigation";

export default function ResultPage() {
  const [result, setResult] = useState<InvestigateResponse | null>(null);
  const [loaded, setLoaded] = useState(false);

  useEffect(() => {
    const stored = sessionStorage.getItem(INVESTIGATION_RESULT_STORAGE_KEY);
    if (stored) {
      setResult(JSON.parse(stored) as InvestigateResponse);
    }
    setLoaded(true);
  }, []);

  if (!loaded) return null;

  if (!result) {
    return (
      <main className="flex min-h-screen flex-col items-center justify-center gap-4 px-4 text-center">
        <p className="text-muted-foreground">No investigation result found.</p>
        <Link href="/" className={cn(buttonVariants())}>
          Start a new investigation
        </Link>
      </main>
    );
  }

  const { incident, report } = result;

  return (
    <main className="mx-auto max-w-7xl px-4 py-10 sm:px-6 lg:px-8">
      <div className="mb-6 flex items-center justify-between">
        <Link
          href="/"
          className="inline-flex items-center gap-1.5 text-sm font-medium text-muted-foreground hover:text-foreground"
        >
          <ArrowLeft className="h-4 w-4" aria-hidden="true" />
          New investigation
        </Link>
        <ExportCenter result={result} />
      </div>

      <div className="grid grid-cols-1 gap-6 lg:grid-cols-[340px_1fr]">
        <div className="min-w-0">
          <IncidentInfoPanel incident={incident} generatedAt={result.generatedAt} modelUsed={result.modelUsed} />
        </div>

        {/*
          min-w-0 overrides this grid item's default min-width:auto. Without it, any
          unwrappable content nested arbitrarily deep inside (e.g. EvidenceCard's <pre>
          log snippets) forces this column's grid track past its 1fr share, stretching
          the whole page horizontally even though nothing visually looks clipped.
        */}
        <div className="min-w-0 space-y-6">
          <ExecutiveSummaryCard report={report} />
          <ConfidenceExplanation result={result} />
          <IncidentSummaryCard result={result} />
          <MetadataRow result={result} />
          <InvestigationMetricsGrid result={result} />
          <TimelineCard timeline={report.timeline} />
          <RootCauseCard rootCause={report.rootCause} />
          <EvidenceCard evidence={report.evidence} />
          <BusinessImpactCard businessImpact={report.businessImpact} />

          <div className="grid grid-cols-1 gap-6 md:grid-cols-3">
            <ActionListCard
              title="Immediate Actions"
              items={report.immediateActions}
              emptyMessage="No immediate actions were identified."
            />
            <ActionListCard
              title="Long-Term Recommendations"
              items={report.longTermRecommendations}
              emptyMessage="No long-term recommendations were identified."
            />
            <ActionListCard
              title="Preventive Measures"
              items={report.preventiveMeasures}
              emptyMessage="No preventive measures were identified."
            />
          </div>

          <PostmortemCard postmortem={report.postmortem} />

          <CommunicationHub incident={incident} report={report} />
        </div>
      </div>
    </main>
  );
}

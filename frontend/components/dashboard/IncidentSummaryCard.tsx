import { CheckCircle2 } from "lucide-react";

import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { SeverityBadge } from "@/components/dashboard/SeverityBadge";
import { formatDateTime } from "@/lib/format";
import type { InvestigateResponse } from "@/types/investigation";

interface IncidentSummaryCardProps {
  result: InvestigateResponse;
}

/** A compact, at-a-glance panel — everything a stakeholder needs before reading the full report. */
export function IncidentSummaryCard({ result }: IncidentSummaryCardProps) {
  const { incident, report } = result;

  return (
    <Card>
      <CardHeader>
        <CardTitle className="text-lg">Incident Summary</CardTitle>
      </CardHeader>
      <CardContent>
        <dl className="grid grid-cols-1 gap-x-6 gap-y-4 sm:grid-cols-2 lg:grid-cols-3">
          <SummaryField label="Incident ID" value={result.investigationId ?? "—"} mono />
          <SummaryField label="Incident Name" value={incident.title} />
          <div className="min-w-0 space-y-1">
            <dt className="text-xs font-medium text-muted-foreground">Severity</dt>
            <dd>
              <SeverityBadge severity={report.severity} />
            </dd>
          </div>
          <div className="min-w-0 space-y-1">
            <dt className="text-xs font-medium text-muted-foreground">Status</dt>
            <dd className="inline-flex items-center gap-1.5 rounded-full border border-status-good/30 bg-status-good/10 px-2.5 py-0.5 text-xs font-medium text-status-good">
              <CheckCircle2 className="h-3.5 w-3.5" aria-hidden="true" />
              Investigated
            </dd>
          </div>
          <SummaryField label="Generated Time" value={formatDateTime(result.generatedAt)} />
          <SummaryField label="Model" value={result.modelUsed} mono />
        </dl>
      </CardContent>
    </Card>
  );
}

function SummaryField({ label, value, mono }: { label: string; value: string; mono?: boolean }) {
  return (
    // min-w-0: same CSS Grid min-width:auto fix as MetricTile — without it, a long
    // truncate (nowrap) value like the model name forces this grid track wider than
    // its allocated share, stretching the whole card past the viewport.
    <div className="min-w-0 space-y-1">
      <dt className="text-xs font-medium text-muted-foreground">{label}</dt>
      <dd className={mono ? "truncate text-sm text-foreground font-mono" : "truncate text-sm text-foreground"}>
        {value}
      </dd>
    </div>
  );
}

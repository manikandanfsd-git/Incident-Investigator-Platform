import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";
import { SeverityBadge } from "@/components/dashboard/SeverityBadge";
import { ConfidenceMeter } from "@/components/dashboard/ConfidenceMeter";
import type { InvestigationReport } from "@/types/investigation";

export function ExecutiveSummaryCard({ report }: { report: InvestigationReport }) {
  return (
    <Card>
      <CardHeader className="space-y-4">
        <div className="flex flex-wrap items-center justify-between gap-3">
          <CardTitle>Executive Summary</CardTitle>
          <SeverityBadge severity={report.severity} />
        </div>
        <p className="text-base leading-relaxed text-foreground">{report.summary}</p>
      </CardHeader>
      <CardContent className="space-y-5">
        <ConfidenceMeter confidence={report.confidence} />

        {report.affectedServices.length > 0 && (
          <div className="space-y-2">
            <span className="text-sm font-medium text-muted-foreground">Affected Services</span>
            <div className="flex flex-wrap gap-2">
              {report.affectedServices.map((service) => (
                <Badge key={service} variant="secondary">
                  {service}
                </Badge>
              ))}
            </div>
          </div>
        )}
      </CardContent>
    </Card>
  );
}

import { FileText, Files } from "lucide-react";

import { Badge } from "@/components/ui/badge";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { MetricTile } from "@/components/dashboard/MetricTile";
import { formatCount, formatDateRange, formatDateTime } from "@/lib/format";
import type { IncidentInfo } from "@/types/investigation";

interface IncidentInfoPanelProps {
  incident: IncidentInfo;
  generatedAt: string;
  modelUsed: string;
}

export function IncidentInfoPanel({ incident, generatedAt, modelUsed }: IncidentInfoPanelProps) {
  return (
    <Card className="h-fit lg:sticky lg:top-6">
      <CardHeader>
        <CardTitle>Incident Information</CardTitle>
      </CardHeader>
      <CardContent className="space-y-5">
        <div>
          <h3 className="font-semibold text-foreground">{incident.title}</h3>
          {incident.description && (
            <p className="mt-1 text-sm text-muted-foreground">{incident.description}</p>
          )}
        </div>

        <div className="grid grid-cols-2 gap-3">
          <MetricTile label="Log Entries" value={formatCount(incident.totalLogEntries)} icon={FileText} />
          <MetricTile label="Source Files" value={formatCount(incident.sourceFiles.length)} icon={Files} />
        </div>

        <div className="space-y-1">
          <span className="text-xs font-medium text-muted-foreground">Time Range</span>
          <p className="text-sm text-foreground">
            {formatDateRange(incident.timeRangeStart, incident.timeRangeEnd)}
          </p>
        </div>

        {incident.servicesSeen.length > 0 && (
          <div className="space-y-2">
            <span className="text-xs font-medium text-muted-foreground">Services Observed</span>
            <div className="flex flex-wrap gap-1.5">
              {incident.servicesSeen.map((service) => (
                <Badge key={service} variant="outline">
                  {service}
                </Badge>
              ))}
            </div>
          </div>
        )}

        <div className="space-y-2">
          <span className="text-xs font-medium text-muted-foreground">Source Files</span>
          <ul className="space-y-1">
            {incident.sourceFiles.map((file) => (
              <li key={file} className="truncate text-sm text-foreground">
                {file}
              </li>
            ))}
          </ul>
        </div>

        <div className="space-y-1 border-t border-border pt-4 text-xs text-muted-foreground">
          <p>Generated {formatDateTime(generatedAt)}</p>
          <p>Model: {modelUsed}</p>
        </div>
      </CardContent>
    </Card>
  );
}

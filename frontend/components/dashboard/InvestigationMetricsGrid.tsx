import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { MetricGrid } from "@/components/dashboard/MetricTile";
import { buildAIUsageItems, buildInvestigationMetricsItems } from "@/lib/metrics";
import type { InvestigateResponse } from "@/types/investigation";

export function InvestigationMetricsGrid({ result }: { result: InvestigateResponse }) {
  return (
    <Card>
      <CardHeader>
        <CardTitle className="text-lg">Investigation Metrics</CardTitle>
      </CardHeader>
      <CardContent>
        <MetricGrid
          items={buildInvestigationMetricsItems(result)}
          className="grid grid-cols-2 gap-3 sm:grid-cols-3 md:grid-cols-4"
        />
        <div className="mt-4 border-t border-border pt-4">
          <h3 className="mb-3 text-sm font-medium text-muted-foreground">AI Usage</h3>
          <MetricGrid
            items={buildAIUsageItems(result)}
            className="grid grid-cols-2 gap-3 sm:grid-cols-4"
          />
        </div>
      </CardContent>
    </Card>
  );
}

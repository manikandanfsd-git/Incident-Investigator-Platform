import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { MetricGrid } from "@/components/dashboard/MetricTile";
import { buildMetadataItems } from "@/lib/metrics";
import type { InvestigateResponse } from "@/types/investigation";

export function MetadataRow({ result }: { result: InvestigateResponse }) {
  return (
    <Card>
      <CardHeader>
        <CardTitle className="text-lg">Investigation Overview</CardTitle>
      </CardHeader>
      <CardContent>
        <MetricGrid
          items={buildMetadataItems(result)}
          className="grid grid-cols-2 gap-3 sm:grid-cols-3 md:grid-cols-4 lg:grid-cols-7"
        />
      </CardContent>
    </Card>
  );
}

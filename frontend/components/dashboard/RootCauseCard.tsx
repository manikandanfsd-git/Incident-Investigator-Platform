import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import type { RootCause } from "@/types/investigation";

export function RootCauseCard({ rootCause }: { rootCause: RootCause }) {
  return (
    <Card>
      <CardHeader>
        <CardTitle>Root Cause</CardTitle>
      </CardHeader>
      <CardContent className="space-y-4">
        <p className="font-medium text-foreground">{rootCause.summary}</p>
        <p className="text-sm leading-relaxed text-muted-foreground">{rootCause.explanation}</p>

        {rootCause.contributingFactors.length > 0 && (
          <div className="space-y-2">
            <span className="text-sm font-medium text-muted-foreground">Contributing Factors</span>
            <ul className="list-disc space-y-1 pl-5 text-sm text-foreground">
              {rootCause.contributingFactors.map((factor, index) => (
                <li key={index}>{factor}</li>
              ))}
            </ul>
          </div>
        )}
      </CardContent>
    </Card>
  );
}

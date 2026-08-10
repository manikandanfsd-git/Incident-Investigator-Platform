import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { getLogSeverityDotClass } from "@/lib/severity";
import { formatDateTime } from "@/lib/format";
import { cn } from "@/lib/utils";
import type { TimelineEntry } from "@/types/investigation";

export function TimelineCard({ timeline }: { timeline: TimelineEntry[] }) {
  return (
    <Card>
      <CardHeader>
        <CardTitle>Timeline</CardTitle>
      </CardHeader>
      <CardContent>
        {timeline.length === 0 ? (
          <p className="text-sm text-muted-foreground">No timeline could be reconstructed from the evidence.</p>
        ) : (
          <ol className="relative space-y-6 border-l border-border pl-6">
            {timeline.map((entry, index) => (
              <li key={index} className="relative">
                <span
                  className={cn(
                    "absolute -left-[1.65rem] top-1 h-3 w-3 rounded-full ring-4 ring-card",
                    getLogSeverityDotClass(entry.severity)
                  )}
                  aria-hidden="true"
                />
                <div className="flex flex-wrap items-baseline gap-x-2 gap-y-0.5">
                  <span className="text-xs font-medium tabular-nums text-muted-foreground">
                    {formatDateTime(entry.timestamp)}
                  </span>
                  {entry.service && (
                    <span className="text-xs font-medium text-muted-foreground">· {entry.service}</span>
                  )}
                </div>
                <p className="mt-0.5 text-sm text-foreground">{entry.event}</p>
              </li>
            ))}
          </ol>
        )}
      </CardContent>
    </Card>
  );
}

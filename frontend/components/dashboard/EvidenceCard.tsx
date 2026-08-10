import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { formatDateTime } from "@/lib/format";
import type { EvidenceItem } from "@/types/investigation";

export function EvidenceCard({ evidence }: { evidence: EvidenceItem[] }) {
  return (
    <Card>
      <CardHeader>
        <CardTitle>Supporting Evidence</CardTitle>
      </CardHeader>
      <CardContent>
        {evidence.length === 0 ? (
          <p className="text-sm text-muted-foreground">No supporting evidence was cited.</p>
        ) : (
          <ul className="space-y-4">
            {evidence.map((item, index) => (
              <li key={index} className="rounded-md border border-border p-3">
                <p className="text-sm text-foreground">{item.description}</p>
                <pre className="mt-2 overflow-x-auto rounded bg-muted px-3 py-2 text-xs text-foreground">
                  <code>{item.snippet}</code>
                </pre>
                <p className="mt-1.5 text-xs text-muted-foreground">
                  {item.source}
                  {item.timestamp ? ` · ${formatDateTime(item.timestamp)}` : ""}
                </p>
              </li>
            ))}
          </ul>
        )}
      </CardContent>
    </Card>
  );
}

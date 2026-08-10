import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";

interface ActionListCardProps {
  title: string;
  items: string[];
  emptyMessage: string;
}

export function ActionListCard({ title, items, emptyMessage }: ActionListCardProps) {
  return (
    <Card>
      <CardHeader>
        <CardTitle className="text-lg">{title}</CardTitle>
      </CardHeader>
      <CardContent>
        {items.length === 0 ? (
          <p className="text-sm text-muted-foreground">{emptyMessage}</p>
        ) : (
          <ol className="space-y-2.5">
            {items.map((item, index) => (
              <li key={index} className="flex gap-2.5 text-sm text-foreground">
                <span className="mt-0.5 flex h-5 w-5 shrink-0 items-center justify-center rounded-full bg-secondary text-xs font-semibold text-secondary-foreground">
                  {index + 1}
                </span>
                <span className="leading-relaxed">{item}</span>
              </li>
            ))}
          </ol>
        )}
      </CardContent>
    </Card>
  );
}

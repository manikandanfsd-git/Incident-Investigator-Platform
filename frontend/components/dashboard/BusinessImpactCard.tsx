import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";

export function BusinessImpactCard({ businessImpact }: { businessImpact: string }) {
  return (
    <Card>
      <CardHeader>
        <CardTitle>Business Impact</CardTitle>
      </CardHeader>
      <CardContent>
        <p className="text-sm leading-relaxed text-foreground">{businessImpact}</p>
      </CardContent>
    </Card>
  );
}

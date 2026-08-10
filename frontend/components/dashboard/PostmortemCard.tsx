import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";

export function PostmortemCard({ postmortem }: { postmortem: string }) {
  const paragraphs = postmortem.split(/\n{2,}/).filter((paragraph) => paragraph.trim().length > 0);

  return (
    <Card>
      <CardHeader>
        <CardTitle>AI-Generated Postmortem</CardTitle>
      </CardHeader>
      <CardContent className="space-y-3">
        {paragraphs.map((paragraph, index) => (
          <p key={index} className="whitespace-pre-line text-sm leading-relaxed text-foreground">
            {paragraph}
          </p>
        ))}
      </CardContent>
    </Card>
  );
}

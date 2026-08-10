import { slugify } from "@/lib/download";
import type { AudienceDraft } from "@/types/communication";

export function communicationFilenameBase(audienceLabel: string): string {
  return `${slugify(audienceLabel)}-communication`;
}

function composeSections(
  fields: AudienceDraft,
  renderLabeledField: (label: string, value: string) => string
): string {
  return fields
    .map((field) => (field.exportLabel ? renderLabeledField(field.exportLabel, field.value) : field.value))
    .join("\n\n");
}

export function buildCommunicationMarkdown(audienceLabel: string, fields: AudienceDraft): string {
  const body = composeSections(fields, (label, value) => `## ${label}\n\n${value}`);
  return `# ${audienceLabel} Communication\n\n${body}`.trim() + "\n";
}

export function buildCommunicationText(audienceLabel: string, fields: AudienceDraft): string {
  const title = `${audienceLabel.toUpperCase()} COMMUNICATION`;
  const body = composeSections(fields, (label, value) => `${label}\n${"-".repeat(label.length)}\n${value}`);
  return `${title}\n${"=".repeat(title.length)}\n\n${body}`.trim() + "\n";
}

import type {
  AudienceDraft,
  ClientCommunication,
  Communication,
  CommunicationAudience,
  CommunicationBundle,
  DraftField,
  SingleBodyCommunication,
  StatusPageCommunication,
} from "@/types/communication";

interface CommunicationTab {
  audience: CommunicationAudience;
  label: string;
  description: string;
}

/** Tab order and copy. Drives both the tab strip and the panels. */
export const COMMUNICATION_TABS: readonly CommunicationTab[] = [
  {
    audience: "CLIENT",
    label: "Client",
    description: "For external customers. Plain English, no internal or technical detail.",
  },
  {
    audience: "ENGINEERING",
    label: "Engineering",
    description: "For developers, SRE, DevOps, and technical leads. Full technical detail.",
  },
  {
    audience: "EXECUTIVE",
    label: "Executive",
    description: "For leadership and product owners. Business impact, under 250 words.",
  },
  {
    audience: "SUPPORT",
    label: "Support",
    description: "For frontline support agents handling customer tickets.",
  },
  {
    audience: "STATUS_PAGE",
    label: "Status Page",
    description: "Four public lifecycle updates, posted as the incident progressed.",
  },
] as const;

/** Headings shown above the single-body audiences' textareas. */
const SINGLE_BODY_LABELS: Record<string, string> = {
  ENGINEERING: "Engineering Update",
  EXECUTIVE: "Executive Brief",
  SUPPORT: "Support Update",
};

const STATUS_PAGE_STAGES = [
  { key: "investigating", label: "Investigating" },
  { key: "identified", label: "Identified" },
  { key: "monitoring", label: "Monitoring" },
  { key: "resolved", label: "Resolved" },
] as const;

/**
 * Normalizes one audience's response into editable fields.
 *
 * This is the single place the backend's three differing response shapes are mapped
 * onto the common field form. Components never branch on audience — they render
 * whatever fields they are handed.
 */
export function toDraftFields(
  audience: CommunicationAudience,
  communication: Communication
): AudienceDraft {
  switch (audience) {
    case "CLIENT": {
      const client = communication as ClientCommunication;
      return [
        {
          key: "subjectLine",
          label: "Subject Line",
          value: client.subjectLine,
          variant: "input",
          exportLabel: "Subject",
        },
        {
          key: "emailBody",
          label: "Email Body",
          value: client.emailBody,
          variant: "textarea",
          exportLabel: null,
        },
      ];
    }
    case "STATUS_PAGE": {
      const statusPage = communication as StatusPageCommunication;
      return STATUS_PAGE_STAGES.map(({ key, label }) => ({
        key,
        label,
        value: statusPage[key],
        variant: "textarea",
        exportLabel: label,
      }));
    }
    default: {
      const single = communication as SingleBodyCommunication;
      return [
        {
          key: "body",
          label: SINGLE_BODY_LABELS[audience] ?? "Message",
          value: single.body,
          variant: "textarea",
          exportLabel: null,
        },
      ];
    }
  }
}

/** Normalizes a full bundle into editable fields for every audience. */
export function bundleToDrafts(
  bundle: CommunicationBundle
): Record<CommunicationAudience, AudienceDraft> {
  return {
    CLIENT: toDraftFields("CLIENT", bundle.client),
    ENGINEERING: toDraftFields("ENGINEERING", bundle.engineering),
    EXECUTIVE: toDraftFields("EXECUTIVE", bundle.executive),
    SUPPORT: toDraftFields("SUPPORT", bundle.support),
    STATUS_PAGE: toDraftFields("STATUS_PAGE", bundle.statusPage),
  };
}

/**
 * Composes a tab's fields into one block of text for copying or downloading.
 * Always reads from the current (possibly edited) field values, never the
 * original AI draft.
 */
export function composeDraftText(fields: AudienceDraft): string {
  return fields.map(composeFieldText).join("\n\n").trim();
}

function composeFieldText(field: DraftField): string {
  if (!field.exportLabel) return field.value;
  return field.variant === "input"
    ? `${field.exportLabel}: ${field.value}`
    : `${field.exportLabel}\n${field.value}`;
}

export function getAudienceLabel(audience: CommunicationAudience): string {
  return COMMUNICATION_TABS.find((tab) => tab.audience === audience)?.label ?? audience;
}

/** Total characters across a tab's fields — what the character count reports. */
export function countDraftCharacters(fields: AudienceDraft): number {
  return fields.reduce((total, field) => total + field.value.length, 0);
}

/** Mirrors backend/app/schemas/communication.py field-for-field. */

export type CommunicationAudience =
  | "CLIENT"
  | "ENGINEERING"
  | "EXECUTIVE"
  | "SUPPORT"
  | "STATUS_PAGE";

export interface ClientCommunication {
  subjectLine: string;
  emailBody: string;
}

export interface SingleBodyCommunication {
  body: string;
}

export interface StatusPageCommunication {
  investigating: string;
  identified: string;
  monitoring: string;
  resolved: string;
}

export type Communication =
  | ClientCommunication
  | SingleBodyCommunication
  | StatusPageCommunication;

export interface CommunicationBundle {
  client: ClientCommunication;
  engineering: SingleBodyCommunication;
  executive: SingleBodyCommunication;
  support: SingleBodyCommunication;
  statusPage: StatusPageCommunication;
}

export interface CommunicationDraft {
  audience: CommunicationAudience;
  communication: Communication;
}

/**
 * One editable field within a tab.
 *
 * The five audiences have different shapes (subject + body, a single body, or four
 * status updates), so they are normalized into this common form. The UI then renders
 * and edits every audience the same way, and copy/export compose from the same
 * structure — no per-audience branching in components.
 */
export interface DraftField {
  key: string;
  label: string;
  value: string;
  /** Subject lines are single-line; everything else is a resizable textarea. */
  variant: "input" | "textarea";
  /**
   * Heading to prefix this field with when copying or exporting the tab.
   * Null for fields whose value should stand alone — an email body needs no
   * "Email Body" heading above it, but a status page update needs "Investigating".
   */
  exportLabel: string | null;
}

/** The editable state of one audience's communication. */
export type AudienceDraft = DraftField[];

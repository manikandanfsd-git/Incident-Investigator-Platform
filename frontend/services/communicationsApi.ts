import { postJson } from "@/services/http";
import type {
  CommunicationAudience,
  CommunicationBundle,
  CommunicationDraft,
} from "@/types/communication";
import type { IncidentInfo, InvestigationReport } from "@/types/investigation";

const NETWORK_ERROR_MESSAGE =
  "Could not reach the communication service. Check that the backend is running.";

/**
 * There is no server-side session — the completed investigation lives in the
 * browser, so it is sent back with each request for the drafts to be built from.
 */
interface CommunicationRequestBody {
  incident: IncidentInfo;
  report: InvestigationReport;
}

/** Drafts all five stakeholder communications in a single AI call. */
export async function generateCommunications(
  incident: IncidentInfo,
  report: InvestigationReport
): Promise<CommunicationBundle> {
  return postJson<CommunicationBundle>(
    "/api/communications/generate",
    { incident, report } satisfies CommunicationRequestBody,
    NETWORK_ERROR_MESSAGE
  );
}

/** Redrafts a single audience's communication, on explicit user request. */
export async function regenerateCommunication(
  incident: IncidentInfo,
  report: InvestigationReport,
  audience: CommunicationAudience
): Promise<CommunicationDraft> {
  return postJson<CommunicationDraft>(
    "/api/communications/regenerate",
    { incident, report, audience },
    NETWORK_ERROR_MESSAGE
  );
}

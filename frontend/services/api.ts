import { ApiRequestError, requestJson } from "@/services/http";
import type { InvestigateResponse } from "@/types/investigation";

// Re-exported so existing callers keep importing the error type from here.
export { ApiRequestError };

export interface InvestigateIncidentInput {
  title: string;
  description?: string;
  files: File[];
}

export async function investigateIncident(
  input: InvestigateIncidentInput
): Promise<InvestigateResponse> {
  const formData = new FormData();
  formData.append("title", input.title);
  if (input.description) {
    formData.append("description", input.description);
  }
  for (const file of input.files) {
    formData.append("files", file);
  }

  // Multipart, so no Content-Type header — the browser sets the boundary itself.
  return requestJson<InvestigateResponse>(
    "/api/investigate",
    { method: "POST", body: formData },
    "Could not reach the investigation service. Check that the backend is running."
  );
}

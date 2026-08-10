"use client";

import { useCallback, useState } from "react";

import { bundleToDrafts, toDraftFields } from "@/lib/communication";
import { ApiRequestError } from "@/services/http";
import { generateCommunications, regenerateCommunication } from "@/services/communicationsApi";
import type { AudienceDraft, CommunicationAudience } from "@/types/communication";
import type { IncidentInfo, InvestigationReport } from "@/types/investigation";

type HubStatus = "idle" | "generating" | "ready" | "error";

type DraftsByAudience = Record<CommunicationAudience, AudienceDraft>;

interface UseCommunicationDraftsResult {
  status: HubStatus;
  error: string | null;
  drafts: DraftsByAudience | null;
  generate: () => Promise<void>;
  updateField: (audience: CommunicationAudience, fieldKey: string, value: string) => void;
  regenerate: (audience: CommunicationAudience) => Promise<void>;
  regeneratingAudience: CommunicationAudience | null;
  regenerateError: string | null;
}

function describeError(error: unknown, fallback: string): string {
  return error instanceof ApiRequestError ? error.message : fallback;
}

/**
 * Owns the Communication Hub's entire editable state: generation, per-field edits,
 * and per-tab regeneration. Kept as one hook (rather than one per tab) because
 * "generate" fills every tab from a single call — the state is naturally shared.
 */
export function useCommunicationDrafts(
  incident: IncidentInfo,
  report: InvestigationReport
): UseCommunicationDraftsResult {
  const [status, setStatus] = useState<HubStatus>("idle");
  const [error, setError] = useState<string | null>(null);
  const [drafts, setDrafts] = useState<DraftsByAudience | null>(null);
  const [regeneratingAudience, setRegeneratingAudience] =
    useState<CommunicationAudience | null>(null);
  const [regenerateError, setRegenerateError] = useState<string | null>(null);

  const generate = useCallback(async () => {
    setStatus("generating");
    setError(null);
    try {
      const bundle = await generateCommunications(incident, report);
      setDrafts(bundleToDrafts(bundle));
      setStatus("ready");
    } catch (caught) {
      setError(
        describeError(caught, "Something went wrong while generating communications.")
      );
      setStatus("error");
    }
  }, [incident, report]);

  const updateField = useCallback(
    (audience: CommunicationAudience, fieldKey: string, value: string) => {
      setDrafts((current) => {
        if (!current) return current;
        return {
          ...current,
          [audience]: current[audience].map((field) =>
            field.key === fieldKey ? { ...field, value } : field
          ),
        };
      });
    },
    []
  );

  const regenerate = useCallback(
    async (audience: CommunicationAudience) => {
      setRegeneratingAudience(audience);
      setRegenerateError(null);
      try {
        const draft = await regenerateCommunication(incident, report, audience);
        setDrafts((current) => {
          const fields = toDraftFields(audience, draft.communication);
          return current ? { ...current, [audience]: fields } : current;
        });
      } catch (caught) {
        setRegenerateError(
          describeError(caught, "Something went wrong while regenerating this communication.")
        );
      } finally {
        setRegeneratingAudience(null);
      }
    },
    [incident, report]
  );

  return {
    status,
    error,
    drafts,
    generate,
    updateField,
    regenerate,
    regeneratingAudience,
    regenerateError,
  };
}

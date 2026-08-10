"use client";

import { AlertTriangle, Check, Copy, FileDown, Loader2, RefreshCw } from "lucide-react";

import { Alert, AlertDescription } from "@/components/ui/alert";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";
import { Textarea } from "@/components/ui/textarea";
import { useClipboard } from "@/hooks/useClipboard";
import {
  buildCommunicationMarkdown,
  buildCommunicationText,
  communicationFilenameBase,
} from "@/lib/communicationExport";
import { composeDraftText, countDraftCharacters } from "@/lib/communication";
import { triggerDownload } from "@/lib/download";
import { formatCount } from "@/lib/format";
import type { AudienceDraft } from "@/types/communication";

interface CommunicationTabPanelProps {
  audienceLabel: string;
  fields: AudienceDraft;
  onFieldChange: (fieldKey: string, value: string) => void;
  onRegenerate: () => void;
  isRegenerating: boolean;
  regenerateError: string | null;
}

export function CommunicationTabPanel({
  audienceLabel,
  fields,
  onFieldChange,
  onRegenerate,
  isRegenerating,
  regenerateError,
}: CommunicationTabPanelProps) {
  const { copied, failed, copy } = useClipboard();
  const characterCount = countDraftCharacters(fields);

  function downloadMarkdown() {
    triggerDownload(
      `${communicationFilenameBase(audienceLabel)}.md`,
      buildCommunicationMarkdown(audienceLabel, fields),
      "text/markdown"
    );
  }

  function downloadText() {
    triggerDownload(
      `${communicationFilenameBase(audienceLabel)}.txt`,
      buildCommunicationText(audienceLabel, fields),
      "text/plain"
    );
  }

  return (
    <div className="space-y-4">
      {fields.map((field) => (
        <div key={field.key} className="space-y-2">
          <Label htmlFor={field.key}>{field.label}</Label>
          {field.variant === "input" ? (
            <Input
              id={field.key}
              value={field.value}
              onChange={(event) => onFieldChange(field.key, event.target.value)}
              disabled={isRegenerating}
            />
          ) : (
            <Textarea
              id={field.key}
              value={field.value}
              onChange={(event) => onFieldChange(field.key, event.target.value)}
              disabled={isRegenerating}
              className="min-h-[160px]"
            />
          )}
        </div>
      ))}

      {regenerateError && (
        <Alert variant="destructive">
          <AlertDescription>{regenerateError}</AlertDescription>
        </Alert>
      )}

      <div className="flex flex-wrap items-center justify-between gap-3 border-t border-border pt-3">
        <span className="text-xs text-muted-foreground">
          {formatCount(characterCount)} characters
        </span>
        <div className="flex flex-wrap gap-2">
          <Button
            type="button"
            variant="outline"
            size="sm"
            onClick={() => copy(composeDraftText(fields))}
          >
            {copied ? (
              <>
                <Check className="mr-1.5 h-3.5 w-3.5" aria-hidden="true" />
                Copied
              </>
            ) : failed ? (
              <>
                <AlertTriangle className="mr-1.5 h-3.5 w-3.5" aria-hidden="true" />
                Copy failed
              </>
            ) : (
              <>
                <Copy className="mr-1.5 h-3.5 w-3.5" aria-hidden="true" />
                Copy
              </>
            )}
          </Button>
          <Button type="button" variant="outline" size="sm" onClick={downloadMarkdown}>
            <FileDown className="mr-1.5 h-3.5 w-3.5" aria-hidden="true" />
            Download MD
          </Button>
          <Button type="button" variant="outline" size="sm" onClick={downloadText}>
            <FileDown className="mr-1.5 h-3.5 w-3.5" aria-hidden="true" />
            Download TXT
          </Button>
          <Button
            type="button"
            variant="outline"
            size="sm"
            onClick={onRegenerate}
            disabled={isRegenerating}
          >
            {isRegenerating ? (
              <>
                <Loader2 className="mr-1.5 h-3.5 w-3.5 animate-spin" aria-hidden="true" />
                Regenerating...
              </>
            ) : (
              <>
                <RefreshCw className="mr-1.5 h-3.5 w-3.5" aria-hidden="true" />
                Regenerate
              </>
            )}
          </Button>
        </div>
      </div>
    </div>
  );
}

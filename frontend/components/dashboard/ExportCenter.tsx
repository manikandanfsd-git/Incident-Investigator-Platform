"use client";

import { useEffect, useRef, useState } from "react";
import { ChevronDown, Download, FileJson, FileText, FileType, type LucideIcon } from "lucide-react";

import { Button } from "@/components/ui/button";
import { triggerDownload } from "@/lib/download";
import {
  buildInvestigationJson,
  buildInvestigationMarkdown,
  buildInvestigationText,
  investigationFilenameBase,
} from "@/lib/investigationExport";
import type { InvestigateResponse } from "@/types/investigation";

interface ExportCenterProps {
  result: InvestigateResponse;
}

interface ExportOption {
  key: "markdown" | "json" | "txt" | "pdf";
  label: string;
  icon: LucideIcon;
  disabled?: boolean;
}

const EXPORT_OPTIONS: ExportOption[] = [
  { key: "markdown", label: "Markdown", icon: FileText },
  { key: "json", label: "JSON", icon: FileJson },
  { key: "txt", label: "TXT", icon: FileType },
  { key: "pdf", label: "PDF (Coming Soon)", icon: FileType, disabled: true },
];

/** "Export Investigation" — a hand-rolled dropdown, matching the rest of components/ui/ (no menu primitive/dependency in this project). */
export function ExportCenter({ result }: ExportCenterProps) {
  const [open, setOpen] = useState(false);
  const containerRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    if (!open) return;

    function handlePointerDown(event: MouseEvent) {
      if (containerRef.current && !containerRef.current.contains(event.target as Node)) {
        setOpen(false);
      }
    }
    function handleKeyDown(event: KeyboardEvent) {
      if (event.key === "Escape") setOpen(false);
    }

    document.addEventListener("mousedown", handlePointerDown);
    document.addEventListener("keydown", handleKeyDown);
    return () => {
      document.removeEventListener("mousedown", handlePointerDown);
      document.removeEventListener("keydown", handleKeyDown);
    };
  }, [open]);

  function handleSelect(key: ExportOption["key"]) {
    const base = investigationFilenameBase(result);
    switch (key) {
      case "markdown":
        triggerDownload(`${base}.md`, buildInvestigationMarkdown(result), "text/markdown");
        break;
      case "json":
        triggerDownload(`${base}.json`, buildInvestigationJson(result), "application/json");
        break;
      case "txt":
        triggerDownload(`${base}.txt`, buildInvestigationText(result), "text/plain");
        break;
      case "pdf":
        return; // Disabled — not implemented for this POC.
    }
    setOpen(false);
  }

  return (
    <div ref={containerRef} className="relative inline-block text-left">
      <Button type="button" variant="outline" onClick={() => setOpen((value) => !value)}>
        <Download className="mr-2 h-4 w-4" aria-hidden="true" />
        Export Investigation
        <ChevronDown className="ml-2 h-4 w-4" aria-hidden="true" />
      </Button>

      {open && (
        <div
          role="menu"
          className="absolute right-0 z-10 mt-2 w-56 rounded-md border border-border bg-card p-1 shadow-md"
        >
          {EXPORT_OPTIONS.map((option) => (
            <button
              key={option.key}
              type="button"
              role="menuitem"
              disabled={option.disabled}
              onClick={() => handleSelect(option.key)}
              className="flex w-full items-center gap-2 rounded-sm px-2 py-1.5 text-left text-sm text-foreground transition-colors hover:bg-accent hover:text-accent-foreground disabled:pointer-events-none disabled:opacity-50"
            >
              <option.icon className="h-4 w-4" aria-hidden="true" />
              {option.label}
            </button>
          ))}
        </div>
      )}
    </div>
  );
}

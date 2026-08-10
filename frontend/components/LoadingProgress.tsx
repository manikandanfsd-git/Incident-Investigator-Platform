"use client";

import { useEffect, useState } from "react";
import { CheckCircle2, Loader2 } from "lucide-react";

import { cn } from "@/lib/utils";

const STAGE_LABELS = [
  "Parsing Logs...",
  "Building Timeline...",
  "Finding Evidence...",
  "Generating Investigation...",
];

// The investigate call typically takes well over a minute; cycling this slowly
// still finishes the sequence long before a real response lands, then holds on
// the last stage rather than looping meaninglessly while the AI call runs.
const STAGE_INTERVAL_MS = 3500;

interface LoadingProgressProps {
  active: boolean;
  complete?: boolean;
  className?: string;
}

/**
 * A simulated, client-side staged progress indicator.
 *
 * There is no real server-sent progress channel for a single request/response
 * investigation call — adding one (SSE/WebSockets) is explicitly out of scope
 * for this POC — so this cycles through the pipeline's known stages on a timer
 * and finishes exactly when the real response arrives, not on its own clock.
 */
export function LoadingProgress({ active, complete, className }: LoadingProgressProps) {
  const [stageIndex, setStageIndex] = useState(0);

  useEffect(() => {
    if (!active || complete) return;
    setStageIndex(0);
    const interval = setInterval(() => {
      setStageIndex((index) => Math.min(index + 1, STAGE_LABELS.length - 1));
    }, STAGE_INTERVAL_MS);
    return () => clearInterval(interval);
  }, [active, complete]);

  if (!active) return null;

  return (
    <div className={cn("flex items-center justify-center gap-2 text-sm", className)}>
      {complete ? (
        <>
          <CheckCircle2 className="h-4 w-4 text-status-good" aria-hidden="true" />
          <span className="text-foreground">Complete</span>
        </>
      ) : (
        <>
          <Loader2 className="h-4 w-4 animate-spin text-muted-foreground" aria-hidden="true" />
          <span aria-live="polite" className="text-muted-foreground">
            {STAGE_LABELS[stageIndex]}
          </span>
        </>
      )}
    </div>
  );
}

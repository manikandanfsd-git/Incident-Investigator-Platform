import { getConfidenceBand } from "@/lib/severity";
import { formatPercent } from "@/lib/format";
import { cn } from "@/lib/utils";

export function ConfidenceMeter({ confidence }: { confidence: number }) {
  const band = getConfidenceBand(confidence);
  const Icon = band.icon;
  const percent = Math.min(100, Math.max(0, Math.round(confidence * 100)));

  return (
    <div className="space-y-2">
      <div className="flex items-baseline justify-between">
        <span className="text-sm font-medium text-muted-foreground">Confidence Score</span>
        <span className="text-2xl font-semibold tabular-nums">{formatPercent(confidence)}</span>
      </div>

      <div
        role="meter"
        aria-valuenow={percent}
        aria-valuemin={0}
        aria-valuemax={100}
        aria-label="Investigation confidence score"
        className="h-2 w-full overflow-hidden rounded-full bg-muted"
      >
        <div
          className={cn("h-full rounded-full transition-[width]", band.fillClass)}
          style={{ width: `${percent}%` }}
        />
      </div>

      <span
        className={cn(
          "inline-flex items-center gap-1.5 rounded-full border px-2 py-0.5 text-xs font-medium",
          band.textClass,
          band.bgClass,
          band.borderClass
        )}
      >
        <Icon className="h-3.5 w-3.5" aria-hidden="true" />
        {band.label}
      </span>
    </div>
  );
}

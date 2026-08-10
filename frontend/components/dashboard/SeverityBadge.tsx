import { SEVERITY_CONFIG } from "@/lib/severity";
import { cn } from "@/lib/utils";
import type { IncidentSeverity } from "@/types/investigation";

export function SeverityBadge({ severity }: { severity: IncidentSeverity }) {
  const config = SEVERITY_CONFIG[severity];
  const Icon = config.icon;

  return (
    <span
      className={cn(
        "inline-flex items-center gap-1.5 rounded-full border px-3 py-1 text-sm font-semibold",
        config.textClass,
        config.bgClass,
        config.borderClass
      )}
    >
      <Icon className="h-4 w-4" aria-hidden="true" />
      {config.label} severity
    </span>
  );
}

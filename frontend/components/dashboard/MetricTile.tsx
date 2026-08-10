import type { MetricItem } from "@/lib/metrics";

type MetricTileProps = Omit<MetricItem, "key">;

/** One stat tile: icon + label + value. */
export function MetricTile({ label, value, icon: Icon }: MetricTileProps) {
  return (
    // min-w-0 overrides the grid item's default min-width:auto — without it, this
    // tile's un-wrappable (truncate = nowrap) value forces its grid track to the
    // value's full intrinsic width instead of the track's actual allocated width,
    // stretching the whole grid past the viewport on long values like a model name.
    <div className="min-w-0 rounded-md border border-border p-3">
      <div className="flex items-center gap-1.5 text-muted-foreground">
        <Icon className="h-3.5 w-3.5 shrink-0" aria-hidden="true" />
        <span className="text-xs font-medium">{label}</span>
      </div>
      <span className="block truncate text-xl font-semibold tabular-nums">{value}</span>
    </div>
  );
}

interface MetricGridProps {
  items: MetricItem[];
  className: string;
}

/** A responsive grid of MetricTiles. Shared by MetadataRow and InvestigationMetricsGrid. */
export function MetricGrid({ items, className }: MetricGridProps) {
  return (
    <div className={className}>
      {items.map(({ key, ...item }) => (
        <MetricTile key={key} {...item} />
      ))}
    </div>
  );
}

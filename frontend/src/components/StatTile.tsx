interface StatTileProps {
  label: string;
  value: string;
  accent?: string;
}

export default function StatTile({ label, value, accent }: StatTileProps) {
  return (
    <div className="rounded-md border border-white/10 bg-[var(--surface-2)] px-4 py-3">
      <div className="text-xs uppercase tracking-wide text-[var(--text-muted)]">{label}</div>
      <div className="mt-1 text-2xl font-semibold tabular-nums" style={accent ? { color: accent } : undefined}>
        {value}
      </div>
    </div>
  );
}

export default function ProgressBar({ percent = 0 }) {
  const clamped = Math.max(0, Math.min(100, percent));

  return (
    <div>
      <div className="mb-1.5 flex items-center justify-between">
        <span className="flex items-center gap-2 text-sm text-text-dim">
          <span className="rec-dot" />
          Processing
        </span>
        <span className="mono-tag text-text-dim">{clamped}%</span>
      </div>
      <div className="h-2 w-full overflow-hidden rounded-full bg-surface-2">
        <div
          className="h-full rounded-full bg-gradient-to-r from-coral to-amber transition-all duration-500 ease-out"
          style={{ width: `${clamped}%` }}
        />
      </div>
    </div>
  );
}

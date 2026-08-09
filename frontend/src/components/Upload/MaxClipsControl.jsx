export default function MaxClipsControl({ value, onChange, disabled }) {
  return (
    <div className="flex items-center justify-between rounded-lg border border-border bg-surface px-4 py-3">
      <div>
        <p className="text-sm font-medium">Clips to generate</p>
        <p className="text-xs text-text-dim">Fewer than this may be produced for short videos</p>
      </div>
      <div className="flex items-center gap-3">
        <input
          type="range"
          min={1}
          max={15}
          value={value}
          disabled={disabled}
          onChange={(e) => onChange(Number(e.target.value))}
          className="w-32 accent-coral"
        />
        <span className="mono-tag w-6 text-right text-text">{value}</span>
      </div>
    </div>
  );
}

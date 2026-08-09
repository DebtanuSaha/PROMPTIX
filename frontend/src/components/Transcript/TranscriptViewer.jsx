import { formatDuration } from "../../utils/formatters";

export default function TranscriptViewer({ segments }) {
  if (!segments.length) {
    return (
      <p className="rounded-lg border border-border bg-surface px-4 py-6 text-center text-sm text-text-dim">
        No transcript available yet.
      </p>
    );
  }

  return (
    <div className="max-h-[32rem] overflow-y-auto rounded-lg border border-border bg-surface">
      {segments.map((segment, index) => (
        <div
          key={`${segment.start}-${index}`}
          className="flex gap-4 border-b border-border px-4 py-2.5 last:border-b-0"
        >
          <span className="mono-tag mt-0.5 shrink-0 text-text-dim">
            {formatDuration(segment.start)}
          </span>
          <p className="text-sm leading-relaxed">{segment.text}</p>
        </div>
      ))}
    </div>
  );
}

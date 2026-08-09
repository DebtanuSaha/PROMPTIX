import ClipCard from "./ClipCard";

export default function ClipGrid({ clips }) {
  if (!clips.length) {
    return (
      <p className="rounded-lg border border-border bg-surface px-4 py-6 text-center text-sm text-text-dim">
        No clips yet. Short or low-highlight source videos may produce none.
      </p>
    );
  }

  return (
    <div className="grid grid-cols-2 gap-4 sm:grid-cols-3 lg:grid-cols-4">
      {clips.map((clip) => (
        <ClipCard key={clip.clip_id} clip={clip} />
      ))}
    </div>
  );
}

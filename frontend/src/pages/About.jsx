const steps = [
  { label: "Extract audio", body: "ffmpeg pulls a clean audio track from your upload." },
  { label: "Transcribe", body: "Whisper (via Groq) turns speech into a timestamped transcript." },
  { label: "Find highlights", body: "An LLM reads the transcript and picks the strongest moments." },
  { label: "Cut clips", body: "Each highlight becomes its own clip, thumbnail, and burned-in subtitles." },
  { label: "Write posts", body: "LinkedIn, Instagram, and Twitter/X content is generated in parallel." },
];

export default function About() {
  return (
    <div className="mx-auto max-w-2xl px-6 py-16">
      <h1 className="font-display text-3xl font-semibold">How Reclip works</h1>
      <p className="mt-2 text-text-dim">
        One upload runs through a five-step pipeline, entirely automatically.
      </p>

      <ol className="mt-8 flex flex-col gap-5">
        {steps.map((step, index) => (
          <li key={step.label} className="flex gap-4">
            <span className="mono-tag mt-0.5 flex h-6 w-6 shrink-0 items-center justify-center rounded-full border border-border text-text-dim">
              {index + 1}
            </span>
            <div>
              <p className="font-medium">{step.label}</p>
              <p className="mt-0.5 text-sm text-text-dim">{step.body}</p>
            </div>
          </li>
        ))}
      </ol>
    </div>
  );
}

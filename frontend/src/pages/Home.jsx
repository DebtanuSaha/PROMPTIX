import { Link } from "react-router-dom";
import { ArrowRight, Scissors, FileText, Share2 } from "lucide-react";

const features = [
  {
    icon: Scissors,
    title: "Highlight clips",
    body: "AI finds the most engaging moments and cuts them into ready-to-post shorts with burned-in subtitles.",
  },
  {
    icon: FileText,
    title: "Full transcript",
    body: "Every word, timestamped, generated straight from the audio.",
  },
  {
    icon: Share2,
    title: "Social posts",
    body: "LinkedIn, Instagram, and Twitter/X copy — written and hashtagged for you.",
  },
];

export default function Home() {
  return (
    <div className="mx-auto max-w-4xl px-6 py-20">
      <div className="flex items-center gap-2 text-coral">
        <span className="rec-dot" />
        <span className="mono-tag uppercase tracking-wider">One upload, everything else</span>
      </div>

      <h1 className="mt-4 font-display text-5xl font-semibold leading-tight sm:text-6xl">
        Turn one long video
        <br />
        into <span className="text-coral">everything</span>.
      </h1>

      <p className="mt-6 max-w-xl text-lg text-text-dim">
        Upload a talk, podcast, or interview. Reclip transcribes it, finds the best moments,
        cuts them into clips, and writes your social posts — automatically.
      </p>

      <Link
        to="/upload"
        className="mt-8 inline-flex items-center gap-2 rounded-lg bg-coral px-5 py-3 font-medium text-bg transition-colors hover:bg-coral-dim"
      >
        Upload a video
        <ArrowRight className="h-4 w-4" />
      </Link>

      <div className="mt-20 grid gap-4 sm:grid-cols-3">
        {features.map(({ icon: Icon, title, body }) => (
          <div key={title} className="rounded-xl border border-border bg-surface p-5">
            <Icon className="h-5 w-5 text-mint" />
            <h3 className="mt-3 font-display text-base font-semibold">{title}</h3>
            <p className="mt-1.5 text-sm text-text-dim">{body}</p>
          </div>
        ))}
      </div>
    </div>
  );
}

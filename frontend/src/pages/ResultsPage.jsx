import { useParams, Link } from "react-router-dom";
import { AlertTriangle, ArrowLeft } from "lucide-react";
import { useVideoStatus } from "../hooks/useVideoStatus";
import { useClips, useTranscript, useContent } from "../hooks/useResults";
import ProgressBar from "../components/Progress/ProgressBar";
import StageList from "../components/Progress/StageList";
import DashboardSummary from "../components/Dashboard/DashboardSummary";
import ClipGrid from "../components/ClipCard/ClipGrid";
import TranscriptViewer from "../components/Transcript/TranscriptViewer";
import PlatformTabs from "../components/GeneratedPosts/PlatformTabs";
import { VIDEO_STATUS } from "../utils/constants";

export default function ResultsPage() {
  const { videoId } = useParams();
  const { video, error: statusError } = useVideoStatus(videoId);

  const isCompleted = video?.status === VIDEO_STATUS.COMPLETED;

  // Only fetch results once the pipeline has actually finished -
  // no point hitting these endpoints while nothing exists yet.
  const { clips } = useClips(isCompleted ? videoId : null);
  const { segments } = useTranscript(isCompleted ? videoId : null);
  const { content } = useContent(isCompleted ? videoId : null);

  if (statusError) {
    return (
      <div className="mx-auto max-w-2xl px-6 py-16">
        <ErrorBanner message="Couldn't reach the backend. Is it running?" />
      </div>
    );
  }

  if (!video) {
    return (
      <div className="mx-auto max-w-2xl px-6 py-16 text-text-dim">Loading…</div>
    );
  }

  if (video.status === VIDEO_STATUS.FAILED) {
    return (
      <div className="mx-auto max-w-2xl px-6 py-16">
        <ErrorBanner
          message={video.error_message || "Processing failed for an unknown reason."}
        />
        <Link to="/upload" className="mt-6 inline-flex items-center gap-2 text-sm text-text-dim hover:text-text">
          <ArrowLeft className="h-4 w-4" />
          Try another video
        </Link>
      </div>
    );
  }

  if (!isCompleted) {
    return (
      <div className="mx-auto max-w-xl px-6 py-16">
        <h1 className="font-display text-2xl font-semibold">{video.original_filename}</h1>
        <p className="mt-1 text-sm text-text-dim">Processing your video…</p>

        <div className="mt-8 flex flex-col gap-6 rounded-xl border border-border bg-surface p-6">
          <ProgressBar percent={video.pipeline_progress ?? 0} />
          <StageList currentStage={video.pipeline_stage} />
        </div>
      </div>
    );
  }

  return (
    <div className="mx-auto max-w-6xl px-6 py-12">
      <h1 className="font-display text-2xl font-semibold">{video.original_filename}</h1>
      <p className="mt-1 text-sm text-text-dim">Processing complete</p>

      <div className="mt-6">
        <DashboardSummary
          video={video}
          clipCount={clips.length}
          contentCount={content.length}
          transcriptSegmentCount={segments.length}
        />
      </div>

      <section className="mt-10">
        <h2 className="mb-3 font-display text-lg font-semibold">Clips</h2>
        <ClipGrid clips={clips} />
      </section>

      <div className="mt-10 grid gap-8 lg:grid-cols-2">
        <section>
          <h2 className="mb-3 font-display text-lg font-semibold">Transcript</h2>
          <TranscriptViewer segments={segments} />
        </section>

        <section>
          <h2 className="mb-3 font-display text-lg font-semibold">Generated posts</h2>
          <PlatformTabs content={content} />
        </section>
      </div>
    </div>
  );
}

function ErrorBanner({ message }) {
  return (
    <div className="flex items-start gap-2 rounded-lg border border-danger/40 bg-danger/5 px-4 py-3 text-sm text-danger">
      <AlertTriangle className="mt-0.5 h-4 w-4 shrink-0" />
      {message}
    </div>
  );
}

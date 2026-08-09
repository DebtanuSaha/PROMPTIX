import { Link, useParams } from "react-router-dom";
import { CheckCircle2, Loader2, XCircle, Clock } from "lucide-react";
import { formatDuration } from "../../utils/formatters";
import { VIDEO_STATUS } from "../../utils/constants";

const STATUS_ICON = {
  [VIDEO_STATUS.COMPLETED]: { icon: CheckCircle2, className: "text-mint" },
  [VIDEO_STATUS.FAILED]: { icon: XCircle, className: "text-danger" },
  [VIDEO_STATUS.PROCESSING]: { icon: Loader2, className: "text-amber animate-spin" },
  [VIDEO_STATUS.QUEUED]: { icon: Clock, className: "text-text-dim" },
  [VIDEO_STATUS.UPLOADED]: { icon: Clock, className: "text-text-dim" },
};

export default function VideoHistoryItem({ video }) {
  const { videoId: activeVideoId } = useParams();
  const isActive = video.video_id === activeVideoId;
  const { icon: StatusIcon, className } = STATUS_ICON[video.status] ?? STATUS_ICON.uploaded;

  return (
    <Link
      to={`/results/${video.video_id}`}
      className={`flex items-center gap-2 rounded-md px-2.5 py-2 text-sm transition-colors ${
        isActive ? "bg-surface-2 text-text" : "text-text-dim hover:bg-surface hover:text-text"
      }`}
    >
      <StatusIcon className={`h-3.5 w-3.5 shrink-0 ${className}`} />
      <span className="min-w-0 flex-1 truncate">{video.original_filename}</span>
      {video.duration_seconds != null && (
        <span className="mono-tag shrink-0 text-text-dim">
          {formatDuration(video.duration_seconds)}
        </span>
      )}
    </Link>
  );
}

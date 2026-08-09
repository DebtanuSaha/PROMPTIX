import { Download, AlertTriangle, Loader2 } from "lucide-react";
import { mediaUrl } from "../../services/api";
import { formatDuration } from "../../utils/formatters";
import { CLIP_STATUS } from "../../utils/constants";

export default function ClipCard({ clip }) {
  if (clip.status === CLIP_STATUS.FAILED) {
    return (
      <div className="flex flex-col items-center justify-center gap-2 rounded-xl border border-danger/40 bg-danger/5 p-6 text-center">
        <AlertTriangle className="h-6 w-6 text-danger" />
        <p className="text-sm font-medium text-danger">This clip failed to generate</p>
        {clip.error_message && (
          <p className="text-xs text-text-dim">{clip.error_message}</p>
        )}
      </div>
    );
  }

  if (clip.status !== CLIP_STATUS.READY) {
    return (
      <div className="flex flex-col items-center justify-center gap-2 rounded-xl border border-border bg-surface p-6 text-center">
        <Loader2 className="h-6 w-6 animate-spin text-amber" />
        <p className="text-sm text-text-dim">Generating…</p>
      </div>
    );
  }

  const videoSrc = mediaUrl(clip.file_url);
  const thumbSrc = mediaUrl(clip.thumbnail_url);

  return (
    <div className="overflow-hidden rounded-xl border border-border bg-surface">
      <video
        src={videoSrc}
        poster={thumbSrc || undefined}
        controls
        className="aspect-[9/16] w-full bg-black object-contain"
      />
      <div className="p-3">
        <p className="line-clamp-2 text-sm font-medium">{clip.title || "Highlight clip"}</p>
        <div className="mt-2 flex items-center justify-between">
          <span className="mono-tag text-text-dim">
            {formatDuration(clip.start_time)}–{formatDuration(clip.end_time)}
          </span>
          <a
            href={videoSrc}
            download
            className="flex items-center gap-1 rounded-md px-2 py-1 text-xs text-mint hover:bg-surface-2"
          >
            <Download className="h-3.5 w-3.5" />
            Download
          </a>
        </div>
      </div>
    </div>
  );
}

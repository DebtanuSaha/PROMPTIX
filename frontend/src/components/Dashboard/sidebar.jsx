import { Link } from "react-router-dom";
import { Plus, Loader2 } from "lucide-react";
import { useVideoContext } from "../../context/VideoContext";
import { groupByDate } from "../../utils/formatters";
import VideoHistoryGroup from "./VideoHistoryGroup";

/**
 * Persistent left-hand dashboard: upload shortcut + video history
 * grouped into collapsible date "folders" (Today, Yesterday, etc).
 * Rendered once in App.jsx, always visible regardless of route.
 */
export default function Sidebar() {
  const { videos, videosLoading, videosError } = useVideoContext();
  const groups = groupByDate(videos);

  return (
    <aside className="flex h-screen w-64 shrink-0 flex-col border-r border-border bg-surface">
      <div className="p-3">
        <Link
          to="/upload"
          className="flex items-center justify-center gap-2 rounded-lg bg-coral px-3 py-2 text-sm font-medium text-bg transition-colors hover:bg-coral-dim"
        >
          <Plus className="h-4 w-4" />
          New video
        </Link>
      </div>

      <div className="flex-1 overflow-y-auto px-2 pb-4">
        {videosLoading && (
          <div className="flex items-center justify-center gap-2 py-8 text-sm text-text-dim">
            <Loader2 className="h-4 w-4 animate-spin" />
            Loading history…
          </div>
        )}

        {videosError && !videosLoading && (
          <p className="px-2.5 py-4 text-xs text-danger">Couldn't load video history.</p>
        )}

        {!videosLoading && !videosError && groups.length === 0 && (
          <p className="px-2.5 py-4 text-xs text-text-dim">No videos uploaded yet.</p>
        )}

        <div className="flex flex-col gap-3">
          {groups.map((group) => (
            <VideoHistoryGroup key={group.label} label={group.label} items={group.items} />
          ))}
        </div>
      </div>
    </aside>
  );
}

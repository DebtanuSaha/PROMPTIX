import { useState } from "react";
import { ChevronDown } from "lucide-react";
import VideoHistoryItem from "./VideoHistoryItem";

/** One collapsible "folder" (e.g. "Today", "This week") in the sidebar. */
export default function VideoHistoryGroup({ label, items, defaultOpen = true }) {
  const [isOpen, setIsOpen] = useState(defaultOpen);

  return (
    <div>
      <button
        onClick={() => setIsOpen((prev) => !prev)}
        className="flex w-full items-center justify-between px-2.5 py-1.5 text-xs font-medium uppercase tracking-wide text-text-dim hover:text-text"
      >
        {label}
        <ChevronDown
          className={`h-3.5 w-3.5 transition-transform ${isOpen ? "" : "-rotate-90"}`}
        />
      </button>

      {isOpen && (
        <div className="flex flex-col gap-0.5">
          {items.map((video) => (
            <VideoHistoryItem key={video.video_id} video={video} />
          ))}
        </div>
      )}
    </div>
  );
}

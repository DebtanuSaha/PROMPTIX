import { useState } from "react";
import { PLATFORMS, PLATFORM_LABELS } from "../../utils/constants";
import PostCard from "./PostCard";

export default function PlatformTabs({ content }) {
  const [active, setActive] = useState(PLATFORMS.LINKEDIN);

  const byPlatform = (platform) => content.find((item) => item.platform === platform);

  if (!content.length) {
    return (
      <p className="rounded-lg border border-border bg-surface px-4 py-6 text-center text-sm text-text-dim">
        No generated posts yet.
      </p>
    );
  }

  return (
    <div>
      <div className="mb-4 flex gap-1 rounded-lg border border-border bg-surface p-1">
        {Object.values(PLATFORMS).map((platform) => (
          <button
            key={platform}
            onClick={() => setActive(platform)}
            className={`flex-1 rounded-md px-3 py-1.5 text-sm transition-colors ${
              active === platform ? "bg-surface-2 text-text" : "text-text-dim hover:text-text"
            }`}
          >
            {PLATFORM_LABELS[platform]}
          </button>
        ))}
      </div>

      {byPlatform(active) ? (
        <PostCard item={byPlatform(active)} />
      ) : (
        <p className="rounded-lg border border-border bg-surface px-4 py-6 text-center text-sm text-text-dim">
          Nothing generated for {PLATFORM_LABELS[active]} yet.
        </p>
      )}
    </div>
  );
}

import { createContext, useContext, useState, useCallback, useEffect } from "react";
import { listVideos } from "../services/api";

/**
 * Single source of truth for:
 *   - currentVideoId: the video currently being uploaded/viewed
 *   - videos: the full history list (powers the sidebar)
 *
 * Centralizing the video list here (rather than each component
 * fetching its own copy) means any action that changes the list -
 * uploading a new video, later deleting one, etc - only has to call
 * refetchVideos() once, and every consumer (sidebar, dashboards,
 * anything added later) updates together.
 */
const VideoContext = createContext(null);

export function VideoProvider({ children }) {
  const [currentVideoId, setCurrentVideoId] = useState(null);
  const [videos, setVideos] = useState([]);
  const [videosLoading, setVideosLoading] = useState(true);
  const [videosError, setVideosError] = useState(null);

  const refetchVideos = useCallback(async () => {
    try {
      const data = await listVideos();
      setVideos(data.videos);
      setVideosError(null);
    } catch (err) {
      setVideosError(err);
    } finally {
      setVideosLoading(false);
    }
  }, []);

  useEffect(() => {
    refetchVideos();
    // Background poll so in-progress videos' status updates in the
    // sidebar even if the user doesn't trigger a manual refetch.
    const interval = setInterval(refetchVideos, 15000);
    return () => clearInterval(interval);
  }, [refetchVideos]);

  const startTracking = useCallback(
    (videoId) => {
      setCurrentVideoId(videoId);
      // Refresh immediately so the new upload appears in the sidebar
      // right away, instead of waiting for the next 15s poll tick.
      refetchVideos();
    },
    [refetchVideos]
  );

  const value = {
    currentVideoId,
    setCurrentVideoId,
    startTracking,
    videos,
    videosLoading,
    videosError,
    refetchVideos,
  };

  return <VideoContext.Provider value={value}>{children}</VideoContext.Provider>;
}

export function useVideoContext() {
  const ctx = useContext(VideoContext);
  if (!ctx) {
    throw new Error("useVideoContext must be used within a VideoProvider");
  }
  return ctx;
}

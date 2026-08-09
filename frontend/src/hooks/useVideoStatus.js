import { useEffect, useRef, useState } from "react";
import { getVideo } from "../services/api";
import { POLL_INTERVAL_MS, VIDEO_STATUS } from "../utils/constants";

/**
 * Polls GET /videos/{videoId} at a fixed interval and stops
 * automatically once the video reaches a terminal status
 * (completed/failed). This is the backend's only source of real-time
 * progress right now - there's no WebSocket/SSE, so polling is the
 * whole "real-time" story.
 */
export function useVideoStatus(videoId) {
  const [video, setVideo] = useState(null);
  const [error, setError] = useState(null);
  const intervalRef = useRef(null);

  useEffect(() => {
    if (!videoId) return undefined;

    let cancelled = false;

    const poll = async () => {
      try {
        const data = await getVideo(videoId);
        if (cancelled) return;
        setVideo(data);
        setError(null);

        if (data.status === VIDEO_STATUS.COMPLETED || data.status === VIDEO_STATUS.FAILED) {
          clearInterval(intervalRef.current);
        }
      } catch (err) {
        if (cancelled) return;
        setError(err);
        clearInterval(intervalRef.current);
      }
    };

    poll(); // fire immediately, don't wait for the first interval tick
    intervalRef.current = setInterval(poll, POLL_INTERVAL_MS);

    return () => {
      cancelled = true;
      clearInterval(intervalRef.current);
    };
  }, [videoId]);

  const isDone = video?.status === VIDEO_STATUS.COMPLETED || video?.status === VIDEO_STATUS.FAILED;

  return { video, error, isDone };
}

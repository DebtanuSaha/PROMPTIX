import { useEffect, useState, useCallback } from "react";
import { getClips, getTranscript, getContent } from "../services/api";

function useFetchOnce(fetchFn, videoId) {
  const [data, setData] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);

  const refetch = useCallback(async () => {
    if (!videoId) return;
    setLoading(true);
    setError(null);
    try {
      const result = await fetchFn(videoId);
      setData(result);
    } catch (err) {
      setError(err);
    } finally {
      setLoading(false);
    }
  }, [fetchFn, videoId]);

  useEffect(() => {
    refetch();
  }, [refetch]);

  return { data, loading, error, refetch };
}

/** GET /clips/{videoId} */
export function useClips(videoId) {
  const { data, loading, error, refetch } = useFetchOnce(getClips, videoId);
  return { clips: data?.clips ?? [], total: data?.total ?? 0, loading, error, refetch };
}

/** GET /transcript/{videoId} */
export function useTranscript(videoId) {
  const { data, loading, error, refetch } = useFetchOnce(getTranscript, videoId);
  return {
    segments: data?.segments ?? [],
    fullText: data?.full_text ?? null,
    loading,
    error,
    refetch,
  };
}

/** GET /content/{videoId} */
export function useContent(videoId) {
  const { data, loading, error, refetch } = useFetchOnce(getContent, videoId);
  return { content: data?.content ?? [], total: data?.total ?? 0, loading, error, refetch };
}

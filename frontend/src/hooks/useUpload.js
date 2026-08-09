import { useState, useCallback } from "react";
import { uploadVideo, startProcessing } from "../services/api";

const STEPS = {
  IDLE: "idle",
  UPLOADING: "uploading",
  STARTING: "starting",
  DONE: "done",
  ERROR: "error",
};

/**
 * Drives the full upload -> process handoff: POST /upload, then
 * POST /process/{video_id}. Callers get an upload progress percentage
 * and the resulting video_id once both calls succeed.
 */
export function useUpload() {
  const [step, setStep] = useState(STEPS.IDLE);
  const [uploadProgress, setUploadProgress] = useState(0);
  const [error, setError] = useState(null);
  const [videoId, setVideoId] = useState(null);

  const upload = useCallback(async (file, maxClips) => {
    setStep(STEPS.UPLOADING);
    setUploadProgress(0);
    setError(null);

    try {
      const uploaded = await uploadVideo(file, setUploadProgress);
      setVideoId(uploaded.video_id);

      setStep(STEPS.STARTING);
      await startProcessing(uploaded.video_id, maxClips);

      setStep(STEPS.DONE);
      return uploaded.video_id;
    } catch (err) {
      setError(err?.response?.data?.detail || err.message || "Upload failed");
      setStep(STEPS.ERROR);
      return null;
    }
  }, []);

  const reset = useCallback(() => {
    setStep(STEPS.IDLE);
    setUploadProgress(0);
    setError(null);
    setVideoId(null);
  }, []);

  return { step, STEPS, uploadProgress, error, videoId, upload, reset };
}

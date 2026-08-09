import { useState } from "react";
import { useNavigate } from "react-router-dom";
import { Loader2, AlertTriangle } from "lucide-react";
import DragDropUpload from "../components/Upload/DragDropUpload";
import MaxClipsControl from "../components/Upload/MaxClipsControl";
import { useUpload } from "../hooks/useUpload";
import { useVideoContext } from "../context/VideoContext";
import { DEFAULT_MAX_CLIPS } from "../utils/constants";

export default function UploadPage() {
  const [file, setFile] = useState(null);
  const [maxClips, setMaxClips] = useState(DEFAULT_MAX_CLIPS);
  const { step, STEPS, uploadProgress, error, upload } = useUpload();
  const { startTracking } = useVideoContext();
  const navigate = useNavigate();

  const isBusy = step === STEPS.UPLOADING || step === STEPS.STARTING;

  const handleSubmit = async () => {
    if (!file) return;
    const videoId = await upload(file, maxClips);
    if (videoId) {
      startTracking(videoId);
      navigate(`/results/${videoId}`);
    }
  };

  return (
    <div className="mx-auto max-w-2xl px-6 py-16">
      <h1 className="font-display text-3xl font-semibold">Upload a video</h1>
      <p className="mt-2 text-text-dim">
        We'll transcribe it, find the best moments, and write your social posts.
      </p>

      <div className="mt-8 flex flex-col gap-4">
        <DragDropUpload onFileSelected={setFile} disabled={isBusy} />
        <MaxClipsControl value={maxClips} onChange={setMaxClips} disabled={isBusy} />

        {error && (
          <div className="flex items-center gap-2 rounded-lg border border-danger/40 bg-danger/5 px-4 py-3 text-sm text-danger">
            <AlertTriangle className="h-4 w-4 shrink-0" />
            {error}
          </div>
        )}

        <button
          onClick={handleSubmit}
          disabled={!file || isBusy}
          className="flex items-center justify-center gap-2 rounded-lg bg-coral px-5 py-3 font-medium text-bg transition-colors hover:bg-coral-dim disabled:cursor-not-allowed disabled:opacity-40"
        >
          {isBusy && <Loader2 className="h-4 w-4 animate-spin" />}
          {step === STEPS.UPLOADING
            ? `Uploading… ${uploadProgress}%`
            : step === STEPS.STARTING
              ? "Starting pipeline…"
              : "Process video"}
        </button>
      </div>
    </div>
  );
}

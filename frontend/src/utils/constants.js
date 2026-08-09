// The backend's base URL. Set VITE_API_BASE_URL in a .env file to
// override for staging/production; defaults to local FastAPI dev server.
export const API_BASE_URL = import.meta.env.VITE_API_BASE_URL || "http://localhost:8000";
export const API_PREFIX = "/api/v1";

// Mirrors app/models/video.py VideoStatus
export const VIDEO_STATUS = {
  UPLOADED: "uploaded",
  QUEUED: "queued",
  PROCESSING: "processing",
  COMPLETED: "completed",
  FAILED: "failed",
};

// Mirrors app/models/clip.py ClipStatus
export const CLIP_STATUS = {
  PENDING: "pending",
  GENERATING: "generating",
  READY: "ready",
  FAILED: "failed",
};

// Mirrors app/models/content.py Platform
export const PLATFORMS = {
  LINKEDIN: "linkedin",
  INSTAGRAM: "instagram",
  TWITTER: "twitter",
};

export const PLATFORM_LABELS = {
  [PLATFORMS.LINKEDIN]: "LinkedIn",
  [PLATFORMS.INSTAGRAM]: "Instagram",
  [PLATFORMS.TWITTER]: "Twitter / X",
};

// Mirrors the pipeline_stage values set throughout
// app/services/pipeline/processing_pipeline.py
export const PIPELINE_STAGES = [
  { key: "extracting_audio", label: "Extracting audio" },
  { key: "transcribing", label: "Transcribing speech" },
  { key: "detecting_highlights", label: "Finding highlights" },
  { key: "generating_clips", label: "Cutting clips" },
  { key: "generating_social_content", label: "Writing captions" },
  { key: "completed", label: "Done" },
];

export const POLL_INTERVAL_MS = 4000;
export const DEFAULT_MAX_CLIPS = 5;

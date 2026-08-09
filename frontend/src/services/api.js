/**
 * API communication with the FastAPI backend.
 *
 * This is the ONLY module in the app that knows about HTTP, URLs, or
 * the shape of backend responses. Components and hooks should always
 * go through here rather than calling axios/fetch directly - that
 * keeps the backend contract in exactly one place.
 *
 * Endpoints used (see backend/app/api/*.py):
 *   POST /api/v1/upload                          -> upload.py
 *   POST /api/v1/process/{video_id}?max_clips=N   -> process.py
 *   GET  /api/v1/videos/{video_id}                -> videos.py
 *   GET  /api/v1/clips/{video_id}                 -> clips.py
 *   GET  /api/v1/transcript/{video_id}             -> transcript.py
 *   GET  /api/v1/content/{video_id}                -> content.py
 *   GET  /api/v1/health                            -> health.py
 */
import axios from "axios";
import { API_BASE_URL, API_PREFIX } from "../utils/constants";

const client = axios.create({
  baseURL: `${API_BASE_URL}${API_PREFIX}`,
  timeout: 30000,
});

export async function getHealth() {
  const { data } = await client.get("/health");
  return data;
}

export async function uploadVideo(file, onUploadProgress) {
  const formData = new FormData();
  formData.append("file", file);

  const { data } = await client.post("/upload", formData, {
    headers: { "Content-Type": "multipart/form-data" },
    onUploadProgress: (event) => {
      if (!onUploadProgress || !event.total) return;
      onUploadProgress(Math.round((event.loaded / event.total) * 100));
    },
  });
  return data;
}

export async function startProcessing(videoId, maxClips) {
  const { data } = await client.post(`/process/${videoId}`, null, {
    params: maxClips ? { max_clips: maxClips } : undefined,
  });
  return data;
}

export async function getVideo(videoId) {
  const { data } = await client.get(`/videos/${videoId}`);
  return data;
}

/** List all uploaded videos, newest first - powers the sidebar/history. */
export async function listVideos(limit = 50) {
  const { data } = await client.get("/videos", { params: { limit } });
  return data; // { total, videos: [...] }
}

export async function getClips(videoId) {
  const { data } = await client.get(`/clips/${videoId}`);
  return data;
}

export async function getTranscript(videoId) {
  const { data } = await client.get(`/transcript/${videoId}`);
  return data;
}

export async function getContent(videoId, platform) {
  const { data } = await client.get(`/content/${videoId}`, {
    params: platform ? { platform } : undefined,
  });
  return data;
}

export function mediaUrl(relativePath) {
  if (!relativePath) return null;
  return `${API_BASE_URL}${relativePath}`;
}

export { API_BASE_URL };

# Reclip Frontend

React + Vite frontend for the AI Content Repurposing Platform.

## Setup

```bash
cd frontend
npm install
```

Confirm `.env` points at your running backend (defaults to `http://localhost:8000`):
```
VITE_API_BASE_URL=http://localhost:8000
```

## Run

```bash
npm run dev
```
Opens at `http://localhost:5173` — this is already in the backend's default
`CORS_ORIGINS` list, so no backend config changes are needed.

Make sure the backend is running first (`uvicorn app.main:app --reload` from
`backend/`, or `docker compose up`), otherwise the upload/results pages will
show connection errors.

## Build

```bash
npm run build
```
Outputs to `dist/`.

## How it talks to the backend

`src/services/api.js` is the **only** file that knows about HTTP or the
backend's URL structure. Every component/hook goes through it:

| Function | Backend endpoint |
|---|---|
| `uploadVideo()` | `POST /api/v1/upload` |
| `startProcessing()` | `POST /api/v1/process/{video_id}` |
| `getVideo()` | `GET /api/v1/videos/{video_id}` |
| `getClips()` | `GET /api/v1/clips/{video_id}` |
| `getTranscript()` | `GET /api/v1/transcript/{video_id}` |
| `getContent()` | `GET /api/v1/content/{video_id}` |
| `mediaUrl()` | resolves `/outputs/...` paths to full URLs |

`src/hooks/useVideoStatus.js` polls `GET /videos/{id}` every 4 seconds while
a video is processing, and stops automatically once it reaches `completed`
or `failed` — this is the app's entire "real-time" mechanism, since the
backend doesn't have WebSockets/SSE.

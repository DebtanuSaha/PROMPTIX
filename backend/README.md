# AI Content Repurposing Platform - Backend

FastAPI backend that turns long-form video into short clips, transcripts,
and social media content (LinkedIn, Instagram, Twitter/X).

> **Status:** This is the foundational, modular backend scaffold. Upload,
> health, and result APIs are fully functional. All AI/video-processing
> logic (transcription, highlight detection, clip generation, subtitle
> burning, and social content generation) is stubbed out with clear
> `TODO`s and raises `NotImplementedError` if called — implementation is
> intentionally out of scope for this stage.

## Project structure

```
backend/
├── app/
│   ├── main.py                  # FastAPI app entry point
│   ├── api/                     # Routers
│   │   ├── health.py            # Health API
│   │   ├── upload.py            # Upload API
│   │   ├── process.py           # Pipeline trigger (stub)
│   │   ├── clips.py             # Result API - clips
│   │   ├── transcript.py        # Result API - transcript
│   │   └── content.py           # Result API - social content
│   ├── services/
│   │   ├── video/               # FFmpeg-based video services (stubs)
│   │   ├── transcription/       # Whisper-based transcription (stubs)
│   │   ├── ai/                  # LLM-based content generation (stubs)
│   │   ├── storage/             # File storage service (implemented)
│   │   └── utils/               # config, logger, helpers (implemented)
│   ├── models/                  # Pydantic schemas
│   └── database/                # MongoDB connection, schemas, repository
├── uploads/                     # Uploaded videos (runtime)
├── outputs/                     # Generated clips/subtitles/thumbnails/etc (runtime)
├── requirements.txt
├── .env / .env.example
└── README.md
```

## Setup

```bash
cd backend
python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env            # then edit values as needed
```

## Run

```bash
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

- API docs (Swagger UI): http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc
- Health check: http://localhost:8000/api/v1/health

## Run with Docker Compose (recommended)

The easiest way to run the backend together with MongoDB is via the
`docker-compose.yml` at the project root (one level above this folder):

```bash
cd ..                     # project root, next to this backend/ folder
docker compose up --build
```

This starts two containers:
- `mongodb` — MongoDB 7 with a persistent named volume
- `backend` — this FastAPI app, connected to `mongodb` via Docker's
  internal network (`MONGODB_URI=mongodb://mongodb:27017`)

Once both are up: http://localhost:8000/api/v1/health should report
`"database_connected": true`.

See the root `docker-compose.yml` and its own notes for details.

## Database

MongoDB is used for persistence via Motor (async driver). If no MongoDB
instance is reachable at `MONGODB_URI`, the API still starts up and falls
back to an in-memory store for the Upload/Result APIs, so you can develop
and test without a running database. Connect a real MongoDB instance for
persistence across restarts.

## Endpoints

| Method | Path                              | Description                          |
|--------|------------------------------------|---------------------------------------|
| GET    | `/api/v1/health`                  | API + database health check           |
| POST   | `/api/v1/upload`                  | Upload a video file                   |
| POST   | `/api/v1/process/{video_id}`      | Queue a video for AI processing       |
| GET    | `/api/v1/clips/{video_id}`        | List generated clips for a video      |
| GET    | `/api/v1/clips/{video_id}/{clip_id}` | Get a single clip                  |
| GET    | `/api/v1/transcript/{video_id}`   | Get transcript data for a video       |
| GET    | `/api/v1/content/{video_id}`      | List generated social content         |
| GET    | `/api/v1/content/{video_id}/{content_id}` | Get a single content item     |

## Next steps (AI implementation)

1. Implement `app/services/transcription/whisper_service.py`.
2. Implement `app/services/ai/highlight_detector.py` + `llm_service.py`.
3. Implement `app/services/video/clip_generator.py`, `subtitle_generator.py`,
   `thumbnail_generator.py` (FFmpeg).
4. Implement the platform-specific generators in `app/services/ai/`.
5. Wire all of the above together inside `app/api/process.py` as a
   background task (e.g. FastAPI `BackgroundTasks` or a task queue).

# AI Content Repurposing Platform

Full-stack project root. 
Currently contains the FastAPI backend + React frontend + MongoDB Atlas DB.

## Project layout

ai-content-repurposer/
│
├── README.md
│   └── Project overview, setup guide, API usage, and features.
│
├── .gitignore
│   └── Ignore unnecessary files like node_modules, uploads, outputs, and .env.
│
├
│
├──────────────────────────────────────────────────────────────
│
├── frontend/                          # React + Vite Frontend
│
│   ├── public/
│   │   └── Store static assets (favicon, images, logos).
│   │
│   ├── src/
│   │
│   │   ├── assets/
│   │   │   └── Store icons, illustrations, fonts, and UI images.
│   │   │
│   │   ├── components/
│   │   │
│   │   │   ├── Upload/
│   │   │   │   └── Video upload and drag-drop components.
│   │   │   │
│   │   │   ├── Dashboard/
│   │   │   │   └── Dashboard cards and summary widgets.
│   │   │   │
│   │   │   ├── ClipCard/
│   │   │   │   └── Display generated short video previews.
│   │   │   │
│   │   │   ├── Transcript/
│   │   │   │   └── Show transcript with timestamps.
│   │   │   │
│   │   │   ├── GeneratedPosts/
│   │   │   │   └── Display LinkedIn, Instagram, Twitter, Blog content.
│   │   │   │
│   │   │   ├── Progress/
│   │   │   │   └── Processing progress indicators.
│   │   │   │
│   │   │   └── Navbar/
│   │   │       └── Navigation bar and routing links.
│   │   │
│   │   ├── pages/
│   │   │
│   │   │   ├── Home.jsx
│   │   │   │   └── Landing page.
│   │   │   │
│   │   │   ├── UploadPage.jsx
│   │   │   │   └── Video upload interface.
│   │   │   │
│   │   │   ├── ResultsPage.jsx
│   │   │   │   └── Display all generated outputs.
│   │   │   │
│   │   │   └── About.jsx
│   │   │       └── Project information.
│   │   │
│   │   ├── services/
│   │   │   └── API communication with FastAPI backend.
│   │   │
│   │   ├── hooks/
│   │   │   └── Custom React hooks.
│   │   │
│   │   ├── context/
│   │   │   └── Global state management.
│   │   │
│   │   ├── utils/
│   │   │   └── Helper functions.
│   │   │
│   │   ├── App.jsx
│   │   │   └── Main application component.
│   │   │
│   │   ├── main.jsx
│   │   │   └── React entry point.
│   │   │
│   │   └── index.css
│   │       └── Global styling.
│   │
│   ├── package.json
│   │   └── Frontend dependencies.
│   │
│   └── vite.config.js
│       └── Vite configuration.
│
├──────────────────────────────────────────────────────────────
│
├── backend/                           # FastAPI Backend
│
│   ├── app/
│   │
│   │   ├── main.py
│   │   │   └── FastAPI application entry point.
│   │   │
│   │   ├── api/
│   │   │
│   │   │   ├── upload.py
│   │   │   │   └── Handle video uploads.
│   │   │   │
│   │   │   ├── process.py
│   │   │   │   └── Start complete AI processing pipeline.
│   │   │   │
│   │   │   ├── clips.py
│   │   │   │   └── Return generated video clips.
│   │   │   │
│   │   │   ├── transcript.py
│   │   │   │   └── Return transcript data.
│   │   │   │
│   │   │   └── content.py
│   │   │       └── Return generated social media content.
│   │   │
│   │   ├── services/
│   │   │
│   │   │   ├── video/
│   │   │   │
│   │   │   │   ├── ffmpeg_service.py
│   │   │   │   │   └── Common FFmpeg utility functions.
│   │   │   │   │
│   │   │   │   ├── audio_extractor.py
│   │   │   │   │   └── Extract audio from uploaded video.
│   │   │   │   │
│   │   │   │   ├── clip_generator.py
│   │   │   │   │   └── Generate short clips from timestamps.
│   │   │   │   │
│   │   │   │   ├── subtitle_generator.py
│   │   │   │   │   └── Burn subtitles into videos.
│   │   │   │   │
│   │   │   │   └── thumbnail_generator.py
│   │   │   │       └── Generate video thumbnails.
│   │   │   │
│   │   │   ├── transcription/
│   │   │   │
│   │   │   │   ├── whisper_service.py
│   │   │   │   │   └── Convert speech to text.
│   │   │   │   │
│   │   │   │   ├── transcript_cleaner.py
│   │   │   │   │   └── Clean and format transcript.
│   │   │   │   │
│   │   │   │   └── timestamp_parser.py
│   │   │   │       └── Process timestamp information.
│   │   │   │
│   │   │   ├── ai/
│   │   │   │
│   │   │   │   ├── llm_service.py
│   │   │   │   │   └── Connect with Groq/OpenAI API.
│   │   │   │   │
│   │   │   │   ├── prompt_templates.py
│   │   │   │   │   └── Store reusable AI prompts.
│   │   │   │   │
│   │   │   │   ├── highlight_detector.py
│   │   │   │   │   └── Detect best video moments.
│   │   │   │   │
│   │   │   │   ├── linkedin_generator.py
│   │   │   │   │   └── Generate LinkedIn posts.
│   │   │   │   │
│   │   │   │   ├── instagram_generator.py
│   │   │   │   │   └── Generate Instagram captions.
│   │   │   │   │
│   │   │   │   ├── twitter_generator.py
│   │   │   │   │   └── Generate Twitter/X threads.
│   │   │   │   │
│   │   │   │   └── hashtag_generator.py
│   │   │   │       └── Generate relevant hashtags.
│   │   │   │
│   │   │   ├── storage/
│   │   │   │   └── Manage uploaded and generated files.
│   │   │   │
│   │   │   └── utils/
│   │   │       ├── logger.py      → Logging
│   │   │       ├── helpers.py     → Utility functions
│   │   │       └── config.py      → Environment configuration
│   │   │
│   │   ├── models/
│   │   │   ├── video.py     → Video metadata model
│   │   │   ├── clip.py      → Clip metadata model
│   │   │   └── content.py   → Generated content model
│   │   │
│   │   └── database/
│   │       ├── mongodb.py   → MongoDB connection
│   │       └── schemas.py   → Database schemas
│   │
│   ├── uploads/
│   │   └── Temporarily store uploaded videos.
│   │
│   ├── outputs/
│   │   ├── clips/         → Generated short videos
│   │   ├── subtitles/     → Subtitle files
│   │   ├── thumbnails/    → Generated thumbnails
│   │   ├── transcripts/   → Transcript files
│   │   └── posts/         → Generated social media content
│   │
│   ├── requirements.txt
│   │   └── Python dependencies.
│   │
│   └── .env
│       └── API keys and environment variables.
│
├──────────────────────────────────────────────────────────────

How to Run:
Root:
    cd D:\Agents\project\content
    .venv\Scripts\activate
    install requirements.txt
Backend:
    cd backend
    python -m uvicorn app.main:app --reload
Frontend:
    npm install
    npm run dev


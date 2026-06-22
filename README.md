# Assignment_Roaster

> AI-powered code feedback that roasts bad code and celebrates great work.

## What it does
Submit a GitHub repository URL and receive:
- **Roast** - Brutally honest critique of weak areas with specific file references
- **Highlights** - Specific praise for what you did well
- **Score** - 0-100 code quality rating
- **Leaderboard Points** - Earn points and compete with other developers

## Tech Stack
- **Backend:** FastAPI + Python 3.11
- **Frontend:** React + Vite + TypeScript + Tailwind CSS
- **Database:** PostgreSQL + SQLAlchemy
- **AI:** Claude API (claude-sonnet-4-6)
- **Auth:** JWT + Google OAuth

## Quick Start

### Prerequisites
- Docker & Docker Compose
- Anthropic API key

### 1. Clone and configure
```bash
cp .env.example .env
# Edit .env and add your ANTHROPIC_API_KEY
```

### 2. Run with Docker
```bash
docker-compose up -d
```

Access:
- Frontend: http://localhost
- Backend API: http://localhost:8000
- API Docs: http://localhost:8000/docs

### Development Mode
```bash
# Backend
cd backend
pip install -r requirements.txt
alembic upgrade head
uvicorn app.main:app --reload

# Frontend (separate terminal)
cd frontend
npm install
npm run dev
```

## Environment Variables
See `.env.example` for all required variables.

| Variable | Required | Description |
|----------|----------|-------------|
| `ANTHROPIC_API_KEY` | Yes | Claude API key for AI feedback |
| `SECRET_KEY` | Yes | JWT signing key |
| `DATABASE_URL` | Yes | PostgreSQL connection string |
| `GITHUB_TOKEN` | Optional | Increases GitHub API rate limit |
| `GOOGLE_CLIENT_ID/SECRET` | Optional | Enable Google OAuth |

## API Documentation
Visit http://localhost:8000/docs for interactive OpenAPI documentation.

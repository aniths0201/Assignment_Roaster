# CLAUDE.md - Assignment_Roaster Project Rules

> Project-specific rules Claude follows in every conversation for this repo.

---

## Project Overview

**Project Name:** Assignment_Roaster
**Description:** AI-powered tool that fetches GitHub repos, roasts weak code, highlights great work, and awards leaderboard points.
**Tech Stack:**
- Backend: FastAPI + Python 3.11+
- Frontend: React + Vite + TypeScript
- Database: PostgreSQL + SQLAlchemy
- Auth: Email/Password + Google OAuth + JWT
- UI: Tailwind CSS + shadcn/ui
- AI: Claude API (claude-sonnet-4-6)

---

## Project Structure

```
assignment-roaster/
├── backend/
│   ├── app/
│   │   ├── main.py
│   │   ├── config.py
│   │   ├── database.py
│   │   ├── models/
│   │   │   ├── user.py
│   │   │   ├── submission.py
│   │   │   ├── feedback.py
│   │   │   └── leaderboard.py
│   │   ├── schemas/
│   │   │   ├── user.py
│   │   │   ├── submission.py
│   │   │   ├── feedback.py
│   │   │   └── leaderboard.py
│   │   ├── routers/
│   │   │   ├── auth.py
│   │   │   ├── submissions.py
│   │   │   ├── feedback.py
│   │   │   ├── leaderboard.py
│   │   │   ├── dashboard.py
│   │   │   ├── admin.py
│   │   │   └── analytics.py
│   │   ├── services/
│   │   │   ├── auth_service.py
│   │   │   ├── submission_service.py
│   │   │   ├── github_service.py      # Fetches repo contents via GitHub API
│   │   │   ├── ai_service.py          # Calls Claude API for roast + highlights
│   │   │   ├── leaderboard_service.py
│   │   │   └── email_service.py
│   │   ├── auth/
│   │   │   ├── jwt.py
│   │   │   ├── oauth.py
│   │   │   └── dependencies.py
│   │   └── background/
│   │       └── tasks.py               # Async background task: process submission
│   ├── alembic/
│   ├── tests/
│   └── requirements.txt
├── frontend/
│   ├── src/
│   │   ├── components/
│   │   │   ├── ui/                    # shadcn/ui components
│   │   │   ├── SubmissionForm.tsx
│   │   │   ├── FeedbackCard.tsx
│   │   │   ├── RoastSection.tsx
│   │   │   ├── HighlightsSection.tsx
│   │   │   ├── LeaderboardTable.tsx
│   │   │   └── ScoreMeter.tsx
│   │   ├── pages/
│   │   │   ├── Landing.tsx
│   │   │   ├── Login.tsx
│   │   │   ├── Register.tsx
│   │   │   ├── Dashboard.tsx
│   │   │   ├── SubmissionDetail.tsx
│   │   │   ├── Leaderboard.tsx
│   │   │   ├── Profile.tsx
│   │   │   └── admin/
│   │   │       ├── AdminDashboard.tsx
│   │   │       ├── AdminUsers.tsx
│   │   │       ├── AdminSubmissions.tsx
│   │   │       └── AdminAnalytics.tsx
│   │   ├── hooks/
│   │   │   ├── useAuth.ts
│   │   │   ├── useSubmissions.ts
│   │   │   └── useLeaderboard.ts
│   │   ├── services/
│   │   │   ├── api.ts                 # Axios instance with interceptors
│   │   │   ├── authService.ts
│   │   │   ├── submissionService.ts
│   │   │   └── leaderboardService.ts
│   │   ├── context/
│   │   │   └── AuthContext.tsx
│   │   └── types/
│   │       ├── user.ts
│   │       ├── submission.ts
│   │       └── feedback.ts
│   ├── package.json
│   └── vite.config.ts
├── skills/
├── agents/
├── PRPs/
└── .claude/commands/
```

---

## Code Standards

### Python (Backend)
```python
# ALWAYS use type hints
def get_submission(db: Session, submission_id: int) -> Submission:
    pass

# ALWAYS use async endpoints
@router.post("/submissions", response_model=SubmissionResponse, status_code=201)
async def create_submission(
    data: SubmissionCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user_optional),
):
    pass
```

### TypeScript (Frontend)
```typescript
// ALWAYS define interfaces — NO any types
interface Submission {
  id: number;
  githubUrl: string;
  submitterName: string;
  status: "pending" | "processing" | "completed" | "failed";
  submittedAt: string;
}

// ALWAYS type async functions
const fetchSubmission = async (id: number): Promise<Submission> => {
  const { data } = await api.get(`/submissions/${id}`);
  return data;
};
```

---

## Module-Specific Rules

### Submissions Module
- `github_url` MUST be validated against pattern `^https://github\.com/[\w.-]+/[\w.-]+$` before any processing
- Never pass raw user-supplied URLs to external HTTP calls without validation (SSRF prevention)
- Submission `status` must only transition: `pending → processing → completed | failed`
- Rate limit: max 5 submissions per user per hour (enforced at router level via slowapi)

### Roast & Review (AI Feedback)
- Always use `claude-sonnet-4-6` (or read from `ANTHROPIC_MODEL` env var) — never hardcode older model IDs
- AI response MUST be parsed into structured JSON: `{roast: str, highlights: [{title, description}], score: int}`
- If AI call fails, set submission status to `failed` and log the error — never silently discard
- Score must always be clamped to 0–100 before storing

### Leaderboard
- Points are additive — never recalculate from scratch, always increment `total_points`
- Recalculate `rank` for all affected users after each new leaderboard entry update
- `average_score` = running average, update on each new feedback (not recomputed from history)

### Admin Routes
- All `/api/v1/admin/*` routes MUST use `Depends(require_admin)` dependency
- Admin actions (leaderboard reset, user deactivation) must be logged to application logger

---

## Forbidden Patterns

### Backend
- `print()` — use `logging.getLogger(__name__)`
- Plain passwords — always bcrypt hash
- Hardcoded secrets — use `config.py` reading from env vars
- Unvalidated GitHub URLs passed to `httpx` — always validate pattern first
- `SELECT *` — specify columns in SQLAlchemy queries
- Synchronous I/O in async endpoints — use `asyncio.to_thread` or async libraries

### Frontend
- `any` type — define a proper interface
- `console.log` in production code
- Inline styles — use Tailwind classes
- Direct `localStorage` access outside `authService.ts`
- Hardcoded `http://localhost:8000` — always use `import.meta.env.VITE_API_URL`

---

## API Conventions

- All endpoints prefixed with `/api/v1/`
- Auth endpoints at `/auth/` (no version prefix)
- Use plural nouns: `/submissions`, `/users`, `/leaderboard`
- HTTP status codes:
  - `200` Success, `201` Created, `202` Accepted (async tasks)
  - `400` Bad Request (validation), `401` Unauthorized, `403` Forbidden
  - `404` Not Found, `409` Conflict, `422` Unprocessable Entity
  - `429` Too Many Requests (rate limit)

---

## Authentication

### JWT Configuration
- Access token: 30 minutes
- Refresh token: 7 days (rotated on use)
- Algorithm: HS256

### Google OAuth
- Validate `state` parameter to prevent CSRF
- Store `oauth_provider="google"` and `oauth_id` on User model
- `hashed_password` is `None` for OAuth-only users

---

## Environment Variables

```env
# Database
DATABASE_URL=postgresql://user:password@localhost:5432/assignment_roaster

# Auth
SECRET_KEY=your-secret-key-change-in-production
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30
REFRESH_TOKEN_EXPIRE_DAYS=7

# Google OAuth
GOOGLE_CLIENT_ID=your-client-id
GOOGLE_CLIENT_SECRET=your-client-secret
GOOGLE_REDIRECT_URI=http://localhost:8000/auth/google/callback

# AI
ANTHROPIC_API_KEY=sk-ant-xxx
ANTHROPIC_MODEL=claude-sonnet-4-6

# GitHub
GITHUB_TOKEN=ghp_xxx  # optional, increases API rate limit

# Email
SMTP_HOST=smtp.gmail.com
SMTP_PORT=587
SMTP_USER=your@email.com
SMTP_PASSWORD=your-app-password
EMAIL_FROM=noreply@assignmentroaster.com

# Frontend
VITE_API_URL=http://localhost:8000
```

---

## Development Commands

```bash
# Backend
cd backend
pip install -r requirements.txt
alembic upgrade head
uvicorn app.main:app --reload

# Frontend
cd frontend
npm install
npm run dev

# Docker (full stack)
docker-compose up -d

# Tests
pytest backend/tests -v --cov=app --cov-report=term-missing

# Linting
ruff check backend/ --fix
cd frontend && npm run lint && npm run type-check
```

---

## Commit Message Format

```
feat(submissions): add GitHub URL validation
fix(feedback): handle Claude API timeout gracefully
feat(leaderboard): add rank recalculation on new feedback
test(auth): add Google OAuth callback tests
refactor(ai_service): extract prompt builder to separate function
```

---

## Skills Reference

| Task | Skill to Read |
|------|---------------|
| Database models | `skills/DATABASE.md` |
| API + Auth | `skills/BACKEND.md` |
| React + UI | `skills/FRONTEND.md` |
| Testing | `skills/TESTING.md` |
| Deployment | `skills/DEPLOYMENT.md` |

---

## Agent Coordination

| Agent | Role |
|-------|------|
| DATABASE-AGENT | User, Submission, Feedback, LeaderboardEntry models + migrations |
| BACKEND-AGENT | All routers, services, GitHub fetcher, Claude AI integration |
| FRONTEND-AGENT | Landing form, Dashboard, Feedback page, Leaderboard, Admin UI |
| DEVOPS-AGENT | Docker Compose, .env.example, GitHub Actions CI |
| TEST-AGENT | Unit + integration tests for all services and routes |
| REVIEW-AGENT | Security audit (SSRF, rate limiting, auth checks) |

---

## Validation

```bash
ruff check backend/ && pytest backend/tests -v
cd frontend && npm run lint && npm run type-check
docker-compose build
```

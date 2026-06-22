# PRP: Assignment_Roaster

> Implementation blueprint for parallel agent execution

---

## METADATA

| Field | Value |
|-------|-------|
| **Product** | Assignment_Roaster |
| **Type** | SaaS |
| **Version** | 1.0 |
| **Created** | 2026-06-22 |
| **Complexity** | High |

---

## PRODUCT OVERVIEW

**Description:** AI-powered tool that accepts GitHub repository links and delivers structured feedback — a brutal-but-fair "roast" of weak areas with specific file/line references, and specific "highlights" celebrating strong work. Each submission earns leaderboard points based on code quality score (0–100).

**Value Proposition:** Students get honest, specific AI feedback on their code instead of vague comments; educators get a gamified submission system with automatic quality scoring and a public leaderboard.

**MVP Scope:**
- [ ] Submit GitHub repo link with name and email
- [ ] AI generates roast + highlights + quality score
- [ ] View detailed feedback result page
- [ ] Submission history for logged-in users
- [ ] Leaderboard with points ranking

---

## TECH STACK

| Layer | Technology | Skill Reference |
|-------|------------|-----------------|
| Backend | FastAPI + Python 3.11+ | skills/BACKEND.md |
| Frontend | React + Vite + TypeScript | skills/FRONTEND.md |
| Database | PostgreSQL + SQLAlchemy 2.x | skills/DATABASE.md |
| Auth | JWT + bcrypt + Google OAuth 2.0 | skills/BACKEND.md |
| UI | Tailwind CSS + shadcn/ui | skills/FRONTEND.md |
| AI | Claude API (claude-sonnet-4-6) | — |
| External | GitHub REST API (v3) | — |
| Email | SMTP / SendGrid | — |
| Testing | pytest + React Testing Library | skills/TESTING.md |
| Deployment | Docker + Docker Compose + GitHub Actions | skills/DEPLOYMENT.md |

---

## DATABASE MODELS

### User
```
id            int          PK, autoincrement
email         str          unique, not null, indexed
hashed_password str        nullable (null for OAuth-only users)
full_name     str          not null
github_username str        nullable
is_active     bool         default True
is_verified   bool         default False
is_admin      bool         default False
oauth_provider str         nullable — "google"
oauth_id      str          nullable, indexed
created_at    datetime     default utcnow
```

### RefreshToken
```
id            int          PK
user_id       int          FK → User, on_delete=CASCADE
token         str          unique, indexed
expires_at    datetime
revoked       bool         default False
created_at    datetime     default utcnow
```

### Submission
```
id            int          PK
user_id       int          FK → User (nullable — guest submissions)
github_url    str          not null
repo_name     str          not null (parsed from URL)
submitter_name  str        not null
submitter_email str        not null
status        enum         pending | processing | completed | failed
submitted_at  datetime     default utcnow
updated_at    datetime     auto-update
```

### Feedback
```
id                  int     PK
submission_id       int     FK → Submission, unique (one-to-one)
roast_text          text    not null
highlights          JSON    array of {title: str, description: str}
score               int     0–100
leaderboard_points  int     25 | 50 | 75 | 100
ai_model_used       str
processing_time_ms  int
created_at          datetime default utcnow
```

### LeaderboardEntry
```
id                int     PK
user_id           int     FK → User, unique
total_points      int     default 0
submission_count  int     default 0
average_score     float   default 0.0
rank              int     computed
updated_at        datetime auto-update
```

---

## MODULES

### Module 1: Authentication
**Agents:** DATABASE-AGENT + BACKEND-AGENT + FRONTEND-AGENT

**Backend Endpoints:**
| Method | Endpoint | Auth | Description |
|--------|----------|------|-------------|
| POST | /auth/register | public | Register with email/password |
| POST | /auth/login | public | Login, returns access + refresh tokens |
| POST | /auth/refresh | public | Exchange refresh token for new access token |
| POST | /auth/logout | bearer | Revoke refresh token |
| GET | /auth/google | public | Redirect to Google OAuth |
| GET | /auth/google/callback | public | Handle Google OAuth callback |
| GET | /auth/me | bearer | Get current user profile |
| PUT | /auth/me | bearer | Update name or github_username |

**Frontend Pages:**
| Route | Page | Components |
|-------|------|------------|
| /login | LoginPage | LoginForm, GoogleOAuthButton, AuthLayout |
| /register | RegisterPage | RegisterForm, AuthLayout |
| /forgot-password | ForgotPasswordPage | ForgotPasswordForm |
| /profile | ProfilePage | ProfileForm (protected) |

**Key Files:**
- `backend/app/routers/auth.py`
- `backend/app/services/auth_service.py`
- `backend/app/auth/jwt.py` — token creation/verification
- `backend/app/auth/oauth.py` — Google OAuth flow
- `backend/app/auth/dependencies.py` — `get_current_user`, `get_current_user_optional`, `require_admin`
- `frontend/src/context/AuthContext.tsx`
- `frontend/src/hooks/useAuth.ts`
- `frontend/src/services/authService.ts`

---

### Module 2: Submissions
**Agents:** BACKEND-AGENT + FRONTEND-AGENT

**Backend Endpoints:**
| Method | Endpoint | Auth | Description |
|--------|----------|------|-------------|
| POST | /api/v1/submissions | optional bearer | Submit a GitHub repo URL |
| GET | /api/v1/submissions | bearer | List current user's submissions |
| GET | /api/v1/submissions/{id} | bearer | Get single submission + status |
| GET | /api/v1/submissions/{id}/status | optional bearer | Poll processing status |

**Validation:**
- `github_url` must match `^https://github\.com/[\w.\-]+/[\w.\-]+$`
- Rate limit: 5 requests per user per hour (slowapi)
- `submitter_email` validated as email format

**Background Task:**
After `POST /submissions` returns 202, a background task:
1. Sets status → `processing`
2. Calls `github_service.fetch_repo_contents(github_url)`
3. Calls `ai_service.generate_feedback(repo_contents)`
4. Saves Feedback record, updates LeaderboardEntry
5. Sets status → `completed` (or `failed` on error)
6. Sends confirmation email via `email_service`

**Frontend Pages:**
| Route | Page | Components |
|-------|------|------------|
| / | LandingPage | SubmissionForm, HeroSection, HowItWorksSection |
| /submissions | SubmissionsListPage | SubmissionTable, StatusBadge (protected) |
| /submissions/{id} | SubmissionDetailPage | RoastSection, HighlightsSection, ScoreMeter, PointsBadge (protected) |

**Key Files:**
- `backend/app/routers/submissions.py`
- `backend/app/services/submission_service.py`
- `backend/app/services/github_service.py` — GitHub API calls
- `backend/app/background/tasks.py` — async processing pipeline
- `frontend/src/pages/Landing.tsx`
- `frontend/src/components/SubmissionForm.tsx`
- `frontend/src/pages/SubmissionDetail.tsx`
- `frontend/src/components/RoastSection.tsx`
- `frontend/src/components/HighlightsSection.tsx`

---

### Module 3: Roast & Review (AI Feedback)
**Agents:** BACKEND-AGENT

**Backend Endpoints:**
| Method | Endpoint | Auth | Description |
|--------|----------|------|-------------|
| GET | /api/v1/submissions/{id}/feedback | bearer | Get structured feedback for a submission |

**GitHub Service (`github_service.py`):**
```python
async def fetch_repo_contents(github_url: str) -> dict:
    # Parse owner/repo from URL
    # GET /repos/{owner}/{repo} — repo metadata
    # GET /repos/{owner}/{repo}/git/trees/HEAD?recursive=1 — file tree
    # Fetch content of: README.md, main source files (*.py/*.js/*.ts, max 10 files), tests/
    # Return structured dict: {repo_info, file_tree, files: [{path, content}]}
```

**AI Service (`ai_service.py`):**
```python
async def generate_feedback(repo_data: dict) -> FeedbackResult:
    # Build prompt with repo contents
    # Call Anthropic API: client.messages.create(model="claude-sonnet-4-6", ...)
    # Parse JSON response: {roast: str, highlights: [{title, description}], score: int}
    # Clamp score to 0–100
    # Compute leaderboard_points: 100/75/50/25 based on score tiers
    # Return FeedbackResult dataclass
```

**Points Formula:**
| Score Range | Points |
|-------------|--------|
| 90–100 | 100 |
| 70–89 | 75 |
| 50–69 | 50 |
| 0–49 | 25 |

**Key Files:**
- `backend/app/services/ai_service.py`
- `backend/app/services/github_service.py`
- `backend/app/routers/feedback.py`

---

### Module 4: Dashboard & Leaderboard
**Agents:** BACKEND-AGENT + FRONTEND-AGENT

**Backend Endpoints:**
| Method | Endpoint | Auth | Description |
|--------|----------|------|-------------|
| GET | /api/v1/dashboard | bearer | Current user stats: total submissions, avg score, total points, rank |
| GET | /api/v1/leaderboard | public | Top 50 users by total_points |
| GET | /api/v1/leaderboard/me | bearer | Current user's leaderboard position |

**Frontend Pages:**
| Route | Page | Components |
|-------|------|------------|
| /dashboard | DashboardPage | StatsCards, SubmissionHistoryTable, MiniLeaderboard (protected) |
| /leaderboard | LeaderboardPage | LeaderboardTable, RankBadge (public) |

**Key Files:**
- `backend/app/routers/dashboard.py`
- `backend/app/routers/leaderboard.py`
- `backend/app/services/leaderboard_service.py`
- `frontend/src/pages/Dashboard.tsx`
- `frontend/src/pages/Leaderboard.tsx`
- `frontend/src/components/LeaderboardTable.tsx`
- `frontend/src/components/ScoreMeter.tsx`

---

### Module 5: Admin Panel
**Agents:** BACKEND-AGENT + FRONTEND-AGENT

**Backend Endpoints:**
| Method | Endpoint | Auth | Description |
|--------|----------|------|-------------|
| GET | /api/v1/admin/users | admin | List all users (paginated) |
| PUT | /api/v1/admin/users/{id} | admin | Toggle is_active or is_admin |
| GET | /api/v1/admin/submissions | admin | All submissions with filters |
| POST | /api/v1/admin/submissions/{id}/retry | admin | Re-trigger AI analysis |
| DELETE | /api/v1/admin/leaderboard | admin | Reset all leaderboard points to 0 |
| GET | /api/v1/admin/stats | admin | Platform-wide: total users, submissions, avg score |

**Frontend Pages:**
| Route | Page | Components |
|-------|------|------------|
| /admin | AdminDashboardPage | StatsCards, RecentSubmissions (admin protected) |
| /admin/users | AdminUsersPage | UserManagementTable, ToggleAdminButton |
| /admin/submissions | AdminSubmissionsPage | SubmissionsTable with filters |

**Key Files:**
- `backend/app/routers/admin.py`
- `frontend/src/pages/admin/AdminDashboard.tsx`
- `frontend/src/pages/admin/AdminUsers.tsx`
- `frontend/src/pages/admin/AdminSubmissions.tsx`

---

### Module 6: Analytics
**Agents:** BACKEND-AGENT + FRONTEND-AGENT

**Backend Endpoints:**
| Method | Endpoint | Auth | Description |
|--------|----------|------|-------------|
| GET | /api/v1/analytics/trends | admin | Submissions per day (last 30 days) |
| GET | /api/v1/analytics/scores | admin | Score distribution histogram (buckets: 0-9, 10-19, ..., 90-100) |
| GET | /api/v1/analytics/top-repos | admin | Most active GitHub orgs/users submitting |

**Frontend Pages:**
| Route | Page | Components |
|-------|------|------------|
| /admin/analytics | AdminAnalyticsPage | SubmissionTrendChart, ScoreDistributionChart, TopReposTable |

**Key Files:**
- `backend/app/routers/analytics.py`
- `frontend/src/pages/admin/AdminAnalytics.tsx`

---

## PHASE EXECUTION PLAN

### Phase 1: Foundation (4 agents in parallel)

**DATABASE-AGENT** — Read `skills/DATABASE.md`
```yaml
Tasks:
  - Create backend/app/database.py (SQLAlchemy async engine)
  - Create backend/app/models/__init__.py
  - Create models: user.py, submission.py, feedback.py, leaderboard.py
  - Create alembic/ config + initial migration
  - Create backend/app/schemas/ (Pydantic v2 schemas for all models)
Outputs:
  - backend/app/database.py
  - backend/app/models/*.py
  - backend/app/schemas/*.py
  - alembic/versions/001_initial.py
```

**BACKEND-AGENT** — Read `skills/BACKEND.md`
```yaml
Tasks:
  - Create backend/app/main.py (FastAPI app, CORS, routers)
  - Create backend/app/config.py (pydantic Settings from env)
  - Create backend/requirements.txt
  - Create backend/app/auth/jwt.py, oauth.py, dependencies.py
  - Scaffold all router files (empty with correct imports)
Outputs:
  - backend/app/main.py
  - backend/app/config.py
  - backend/requirements.txt
  - backend/app/auth/*.py
```

**FRONTEND-AGENT** — Read `skills/FRONTEND.md`
```yaml
Tasks:
  - Scaffold Vite + React + TypeScript project (frontend/)
  - Install: tailwindcss, shadcn/ui, axios, react-router-dom, react-query
  - Configure tailwind.config.ts, tsconfig.json (strict mode)
  - Create folder structure: pages/, components/, hooks/, services/, context/, types/
  - Create frontend/src/services/api.ts (axios instance with JWT interceptors)
  - Create frontend/src/types/*.ts (all TypeScript interfaces)
  - Create AuthContext.tsx
Outputs:
  - frontend/ (full Vite scaffold)
  - frontend/src/services/api.ts
  - frontend/src/types/*.ts
  - frontend/src/context/AuthContext.tsx
```

**DEVOPS-AGENT** — Read `skills/DEPLOYMENT.md`
```yaml
Tasks:
  - Create docker-compose.yml (postgres, backend, frontend)
  - Create backend/Dockerfile
  - Create frontend/Dockerfile
  - Create .env.example
  - Create .github/workflows/ci.yml (lint + test on PR)
Outputs:
  - docker-compose.yml
  - backend/Dockerfile
  - frontend/Dockerfile
  - .env.example
  - .github/workflows/ci.yml
```

**Validation Gate 1:**
```bash
cd backend && pip install -r requirements.txt
alembic upgrade head
cd ../frontend && npm install && npm run type-check
docker-compose config
```

---

### Phase 2: Core Modules (agents in parallel per module)

**BACKEND-AGENT** — All API routers and services
```yaml
Order (sequential within agent, some parallel):
  1. auth router + auth_service (register, login, refresh, Google OAuth)
  2. submission router + submission_service + github_service + ai_service
  3. background/tasks.py (async processing pipeline)
  4. feedback router
  5. leaderboard router + leaderboard_service
  6. dashboard router
  7. email_service.py
  8. admin router
  9. analytics router
  10. Add slowapi rate limiting to submission + auth routers
Outputs:
  - backend/app/routers/*.py (all 7 routers fully implemented)
  - backend/app/services/*.py (all 6 services)
  - backend/app/background/tasks.py
```

**FRONTEND-AGENT** — All pages and components (can start after Phase 1)
```yaml
Order:
  1. Auth pages: Login, Register, ForgotPassword
  2. LandingPage + SubmissionForm
  3. SubmissionDetailPage + RoastSection + HighlightsSection + ScoreMeter
  4. DashboardPage + SubmissionHistoryTable + StatsCards
  5. LeaderboardPage + LeaderboardTable
  6. ProfilePage
  7. Admin pages: AdminDashboard, AdminUsers, AdminSubmissions, AdminAnalytics
  8. React Router setup (with protected route wrapper)
Outputs:
  - frontend/src/pages/*.tsx (all 13 pages)
  - frontend/src/components/*.tsx (all shared components)
  - frontend/src/hooks/*.ts
  - frontend/src/services/*.ts
```

**Validation Gate 2:**
```bash
ruff check backend/ && mypy backend/app
cd frontend && npm run lint && npm run type-check
curl http://localhost:8000/health
```

---

### Phase 3: Quality (3 agents in parallel)

**TEST-AGENT** — Read `skills/TESTING.md`
```yaml
Backend tests (pytest):
  - tests/test_auth.py — register, login, refresh, OAuth flow
  - tests/test_submissions.py — create, list, status, rate limiting
  - tests/test_feedback.py — feedback retrieval
  - tests/test_leaderboard.py — points calculation, ranking
  - tests/test_admin.py — admin-only access control
  - tests/conftest.py — fixtures: test_db, auth_headers, sample_submission
Target: 80%+ coverage
Frontend tests (React Testing Library):
  - SubmissionForm.test.tsx — validation, submit, error states
  - LeaderboardTable.test.tsx — renders rows, rank display
  - AuthContext.test.tsx — login/logout state
```

**REVIEW-AGENT** — Security + code quality audit
```yaml
Security checklist:
  - SSRF: GitHub URL validated before any HTTP call
  - Rate limiting active on /auth/* and /api/v1/submissions
  - JWT secret loaded from env (never hardcoded)
  - Admin routes all use require_admin dependency
  - OAuth state parameter validated
  - SQL injection: only SQLAlchemy ORM used (no raw SQL)
  - XSS: no dangerouslySetInnerHTML in frontend
Code quality:
  - All Python functions have type hints
  - No any types in TypeScript
  - Error handling on all async operations
```

**Final Validation:**
```bash
pytest backend/tests --cov=app --cov-report=term-missing --cov-fail-under=80
cd frontend && npm test -- --watchAll=false
docker-compose up -d
curl http://localhost:8000/health
curl http://localhost:5173
```

---

## VALIDATION GATES

| Gate | Commands |
|------|----------|
| 1 — Foundation | `alembic upgrade head` · `npm install` · `npm run type-check` · `docker-compose config` |
| 2 — Modules | `ruff check backend/` · `mypy backend/app` · `npm run lint` · `npm run type-check` |
| 3 — Quality | `pytest --cov --cov-fail-under=80` · `npm test` |
| Final | `docker-compose up -d` · `curl localhost:8000/health` · `curl localhost:5173` |

---

## ENVIRONMENT VARIABLES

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

# GitHub API (optional — increases rate limit from 60 to 5000 req/hr)
GITHUB_TOKEN=ghp_xxx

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

## AGENT DISPATCH SUMMARY

```yaml
Phase 1 (parallel — all 4 at once):
  DATABASE-AGENT:  models + migrations + schemas
  BACKEND-AGENT:   project scaffold + auth skeleton
  FRONTEND-AGENT:  Vite setup + types + AuthContext
  DEVOPS-AGENT:    Docker + CI/CD

Phase 2 (parallel — 2 at once):
  BACKEND-AGENT:   all 7 routers + 6 services + background tasks
  FRONTEND-AGENT:  all 13 pages + components + routing

Phase 3 (parallel — 3 at once):
  TEST-AGENT:      backend pytest + frontend RTL
  REVIEW-AGENT:    security + code quality audit
  (ORCHESTRATOR):  integration check + final validation
```

---

## DELIVERABLES CHECKLIST

### Backend
- [ ] `backend/app/main.py` — FastAPI app with all routers registered
- [ ] `backend/app/config.py` — Pydantic Settings
- [ ] `backend/app/database.py` — async SQLAlchemy engine + session
- [ ] `backend/app/models/` — 5 model files
- [ ] `backend/app/schemas/` — Pydantic v2 request/response schemas
- [ ] `backend/app/routers/` — auth, submissions, feedback, leaderboard, dashboard, admin, analytics
- [ ] `backend/app/services/` — auth, submission, github, ai, leaderboard, email
- [ ] `backend/app/auth/` — jwt, oauth, dependencies
- [ ] `backend/app/background/tasks.py`
- [ ] `backend/alembic/` — migration setup + initial migration
- [ ] `backend/requirements.txt`
- [ ] `backend/tests/` — 80%+ coverage

### Frontend
- [ ] `frontend/src/types/` — user.ts, submission.ts, feedback.ts
- [ ] `frontend/src/context/AuthContext.tsx`
- [ ] `frontend/src/services/api.ts` — axios with interceptors
- [ ] `frontend/src/services/` — authService, submissionService, leaderboardService
- [ ] `frontend/src/hooks/` — useAuth, useSubmissions, useLeaderboard
- [ ] `frontend/src/pages/` — 13 pages
- [ ] `frontend/src/components/` — SubmissionForm, RoastSection, HighlightsSection, ScoreMeter, LeaderboardTable, StatusBadge, StatsCards
- [ ] React Router config with protected routes + admin routes

### Infrastructure
- [ ] `docker-compose.yml`
- [ ] `backend/Dockerfile`
- [ ] `frontend/Dockerfile`
- [ ] `.env.example`
- [ ] `.github/workflows/ci.yml`

---

## NEXT STEP

Execute with parallel agents:
```bash
/execute-prp PRPs/assignment-roaster-prp.md
```

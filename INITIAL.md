# INITIAL.md - Assignment_Roaster Product Definition

> AI-powered tool that roasts GitHub assignments and highlights great work — with leaderboard points and submission history.

---

## PRODUCT

**Name:** Assignment_Roaster

**Description:** Students submit their GitHub repository links along with their name and email. The AI analyzes the code, delivers a brutally honest "roast" for weak areas and celebrates specific highlights for strong work. Each submission earns leaderboard points based on code quality.

**Target User:** Students submitting assignments for feedback; educators running coding courses or hackathons.

**Type:** SaaS (Software as a Service)

---

## TECH STACK

| Layer | Choice |
|-------|--------|
| Backend | FastAPI + Python 3.11+ |
| Frontend | React + TypeScript + Vite |
| Database | PostgreSQL + SQLAlchemy |
| Auth | Email/Password + Google OAuth + JWT |
| UI | Tailwind CSS + shadcn/ui |
| Payments | None |
| AI | Claude API (claude-sonnet-4-6) |

---

## MODULES

### Module 1: Authentication

**Description:** User registration, login, Google OAuth, and JWT-based session management.

**Models:**
```
User:
  - id: int (PK)
  - email: str (unique)
  - hashed_password: str (nullable for OAuth users)
  - full_name: str
  - github_username: str (optional)
  - is_active: bool (default True)
  - is_verified: bool (default False)
  - is_admin: bool (default False)
  - oauth_provider: str (nullable — "google")
  - oauth_id: str (nullable)
  - created_at: datetime

RefreshToken:
  - id: int (PK)
  - user_id: int (FK → User)
  - token: str (unique)
  - expires_at: datetime
  - revoked: bool (default False)
  - created_at: datetime
```

**Endpoints:**
```
POST /auth/register        - Register with email/password
POST /auth/login           - Login, returns access + refresh tokens
POST /auth/refresh         - Refresh access token
POST /auth/logout          - Revoke refresh token
GET  /auth/google          - Redirect to Google OAuth
GET  /auth/google/callback - Handle Google OAuth callback
GET  /auth/me              - Get current user profile
PUT  /auth/me              - Update profile (name, github_username)
```

**Frontend Pages:**
```
/login           - Login form (email/password + Google button)
/register        - Registration form
/forgot-password - Password reset request
/profile         - User profile & settings (protected)
```

---

### Module 2: Submissions

**Description:** Students submit their GitHub repo link along with their name and email. Authenticated users have their info pre-filled. Tracks submission history per user.

**Models:**
```
Submission:
  - id: int (PK)
  - user_id: int (FK → User, nullable for guest submissions)
  - github_url: str (must be valid GitHub repo URL)
  - repo_name: str (parsed from URL)
  - submitter_name: str
  - submitter_email: str
  - status: enum (pending, processing, completed, failed)
  - submitted_at: datetime
  - updated_at: datetime
```

**Endpoints:**
```
POST /api/v1/submissions              - Submit a GitHub repo link
GET  /api/v1/submissions              - List current user's submissions
GET  /api/v1/submissions/{id}         - Get single submission detail
GET  /api/v1/submissions/{id}/status  - Poll submission processing status
```

**Validation Rules:**
- `github_url` must match pattern `https://github.com/{owner}/{repo}`
- `submitter_email` must be valid email format
- `submitter_name` required, max 100 chars
- Rate limit: max 5 submissions per user per hour

**Frontend Pages:**
```
/              - Landing page with submission form (name, email, GitHub URL)
/submissions   - Submission history list (protected)
/submissions/{id} - Single submission detail with feedback (protected)
```

---

### Module 3: Roast & Review (AI Feedback)

**Description:** After a submission is created, a background worker fetches the GitHub repo contents via the GitHub API and sends them to the Claude AI. The AI returns a structured roast (critique) and highlights (good work), plus a score used to award leaderboard points.

**Models:**
```
Feedback:
  - id: int (PK)
  - submission_id: int (FK → Submission, unique)
  - roast_text: text (the harsh-but-fair critique)
  - highlights: JSON (array of {title: str, description: str})
  - score: int (0–100, overall code quality score)
  - leaderboard_points: int (derived from score)
  - ai_model_used: str
  - processing_time_ms: int
  - created_at: datetime
```

**Endpoints:**
```
GET /api/v1/submissions/{id}/feedback - Get feedback for a submission
```

**AI Prompt Structure:**
- Fetch repo file tree and key files (README, main source files, tests)
- Prompt includes: roast the weak areas with specific file/line references, celebrate highlights with specific examples, score 0–100 based on code quality, readability, tests, documentation
- Response is structured JSON: `{roast, highlights[], score}`

**Leaderboard Points Formula:**
- score 90–100 → 100 points
- score 70–89  → 75 points
- score 50–69  → 50 points
- score 0–49   → 25 points (for submitting)

**Frontend Pages:**
```
/submissions/{id} - Feedback display:
  - Roast section (red/orange themed, bold critique)
  - Highlights section (green themed, specific praise cards)
  - Score meter (0–100)
  - Points earned badge
```

---

### Module 4: Dashboard

**Description:** Authenticated users see their full submission history and their position on the leaderboard.

**Models:**
```
LeaderboardEntry:
  - id: int (PK)
  - user_id: int (FK → User, unique)
  - total_points: int (sum of all feedback.leaderboard_points)
  - submission_count: int
  - average_score: float
  - rank: int (computed, updated on each new feedback)
  - updated_at: datetime
```

**Endpoints:**
```
GET /api/v1/dashboard              - Current user's stats summary
GET /api/v1/leaderboard            - Top 50 users by total_points
GET /api/v1/leaderboard/me         - Current user's rank and stats
```

**Frontend Pages:**
```
/dashboard    - Main dashboard:
  - Stats cards (total submissions, avg score, total points, rank)
  - Submission history table (date, repo, score, points, status)
  - Mini leaderboard widget (top 10)
/leaderboard  - Full leaderboard table (rank, name, points, avg score, submissions)
```

---

### Module 5: Admin Panel

**Description:** Admins can view all users and submissions, manually trigger re-analysis, and reset the leaderboard.

**Endpoints:**
```
GET    /api/v1/admin/users                    - List all users (paginated)
PUT    /api/v1/admin/users/{id}               - Update user (toggle admin, deactivate)
GET    /api/v1/admin/submissions              - List all submissions (paginated, filterable)
POST   /api/v1/admin/submissions/{id}/retry   - Re-trigger AI analysis
DELETE /api/v1/admin/leaderboard              - Reset leaderboard (points → 0)
GET    /api/v1/admin/stats                    - Platform-wide statistics
```

**Frontend Pages:**
```
/admin              - Admin dashboard (stats overview)
/admin/users        - User management table
/admin/submissions  - All submissions with filters (status, date)
```

---

### Module 6: Analytics

**Description:** Aggregate metrics on submission trends, score distributions, and usage.

**Endpoints:**
```
GET /api/v1/analytics/trends  - Submissions per day (last 30 days)
GET /api/v1/analytics/scores  - Score distribution histogram
GET /api/v1/analytics/top-repos - Most common GitHub orgs/users submitting
```

**Frontend Pages:**
```
/admin/analytics - Charts: submission volume, score distribution, daily active users
```

---

## MVP SCOPE

### Must Have (MVP)
- [x] Submit GitHub link with name and email
- [x] AI generates roast + highlights feedback
- [x] View feedback result page
- [x] Submission history for logged-in users
- [x] Leaderboard with points

### Nice to Have (Post-MVP)
- [ ] Email notification when feedback is ready
- [ ] Admin panel
- [ ] Analytics dashboard
- [ ] Guest submissions (no login required)
- [ ] Share feedback via public link
- [ ] Webhook for instructor integrations

---

## ACCEPTANCE CRITERIA

### Authentication
- [ ] User can register with email/password
- [ ] User can login with email/password and receive JWT tokens
- [ ] Google OAuth login works end-to-end
- [ ] Refresh token rotates on use
- [ ] Protected routes redirect unauthenticated users to /login

### Submissions
- [ ] Form validates GitHub URL format before submission
- [ ] Submission status updates from pending → processing → completed
- [ ] User can view their full submission history
- [ ] Rate limiting prevents more than 5 submissions/hour

### Roast & Review
- [ ] AI feedback is generated for every completed submission
- [ ] Roast contains specific file/line references
- [ ] Highlights contain at least 1–3 specific positive callouts
- [ ] Score between 0–100 is always returned
- [ ] Leaderboard points are correctly computed and stored

### Dashboard & Leaderboard
- [ ] Dashboard shows correct totals (submissions, avg score, points, rank)
- [ ] Leaderboard ranks update after each new feedback
- [ ] Top 50 leaderboard is publicly visible

### Quality
- [ ] All API endpoints documented in OpenAPI (auto via FastAPI)
- [ ] Backend test coverage 80%+
- [ ] TypeScript strict mode passes (no `any`)
- [ ] Docker builds and runs successfully

---

## SPECIAL REQUIREMENTS

### Security
- [x] Rate limiting on submission endpoints (5/hour/user)
- [x] Rate limiting on auth endpoints (10 attempts/15 min)
- [x] GitHub URL validation (no SSRF via arbitrary URLs)
- [x] Input sanitization on all text fields
- [x] Admin routes protected by `is_admin` flag check
- [x] CSRF protection on OAuth state parameter

### External Integrations
- [x] GitHub API — fetch repo file tree and file contents (unauthenticated for public repos, token for higher rate limits)
- [x] Claude API — AI feedback generation (claude-sonnet-4-6 model)
- [x] Email service — confirmation email on submission + feedback-ready notification (SMTP or SendGrid)

### Environment Variables
```env
DATABASE_URL=postgresql://user:pass@localhost:5432/assignment_roaster
SECRET_KEY=your-secret-key-change-in-production
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30
REFRESH_TOKEN_EXPIRE_DAYS=7

GOOGLE_CLIENT_ID=xxx
GOOGLE_CLIENT_SECRET=xxx
GOOGLE_REDIRECT_URI=http://localhost:8000/auth/google/callback

ANTHROPIC_API_KEY=sk-ant-xxx
GITHUB_TOKEN=ghp_xxx  # optional, increases rate limit

SMTP_HOST=smtp.gmail.com
SMTP_PORT=587
SMTP_USER=your@email.com
SMTP_PASSWORD=your-app-password
EMAIL_FROM=noreply@assignmentroaster.com

VITE_API_URL=http://localhost:8000
```

---

## AGENTS

| Agent | Role | Works On |
|-------|------|----------|
| DATABASE-AGENT | Creates all models and Alembic migrations | User, Submission, Feedback, LeaderboardEntry, RefreshToken |
| BACKEND-AGENT | Builds all API endpoints, auth, GitHub fetcher, Claude integration | All routers, services, background tasks |
| FRONTEND-AGENT | Creates all UI pages and components | Landing, Dashboard, Feedback, Leaderboard, Admin |
| DEVOPS-AGENT | Docker Compose, CI/CD, environment setup | docker-compose.yml, .env.example, GitHub Actions |
| TEST-AGENT | Unit + integration tests | All backend services and API routes |
| REVIEW-AGENT | Security audit and code quality review | All code before merge |

---

## NEXT STEPS

```bash
/generate-prp INITIAL.md
```

Then:

```bash
/execute-prp PRPs/assignment-roaster-prp.md
```

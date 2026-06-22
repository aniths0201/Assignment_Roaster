import logging
from datetime import datetime, timedelta, timezone
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from sqlalchemy import func, cast, Date
from app.database import get_db
from app.auth.dependencies import require_admin
from app.models.user import User
from app.models.submission import Submission
from app.models.feedback import Feedback

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/analytics", tags=["analytics"])


@router.get("/trends")
async def submission_trends(
    days: int = 30,
    db: Session = Depends(get_db),
    _: User = Depends(require_admin),
) -> list[dict]:
    since = datetime.now(timezone.utc) - timedelta(days=days)
    rows = (
        db.query(cast(Submission.submitted_at, Date).label("date"), func.count(Submission.id).label("count"))
        .filter(Submission.submitted_at >= since)
        .group_by(cast(Submission.submitted_at, Date))
        .order_by(cast(Submission.submitted_at, Date))
        .all()
    )
    return [{"date": str(row.date), "count": row.count} for row in rows]


@router.get("/scores")
async def score_distribution(
    db: Session = Depends(get_db),
    _: User = Depends(require_admin),
) -> list[dict]:
    feedbacks = db.query(Feedback.score).all()
    buckets = {f"{i*10}-{i*10+9}": 0 for i in range(10)}
    for (score,) in feedbacks:
        bucket_idx = min(score // 10, 9)
        key = f"{bucket_idx*10}-{bucket_idx*10+9}"
        buckets[key] += 1
    return [{"range": k, "count": v} for k, v in buckets.items()]


@router.get("/top-repos")
async def top_repos(
    limit: int = 10,
    db: Session = Depends(get_db),
    _: User = Depends(require_admin),
) -> list[dict]:
    rows = (
        db.query(Submission.repo_name, func.count(Submission.id).label("count"))
        .group_by(Submission.repo_name)
        .order_by(func.count(Submission.id).desc())
        .limit(limit)
        .all()
    )
    return [{"repo": row.repo_name, "count": row.count} for row in rows]

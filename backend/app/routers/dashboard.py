import logging
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from sqlalchemy import func
from app.database import get_db
from app.auth.dependencies import get_current_user
from app.models.user import User
from app.models.submission import Submission, SubmissionStatus
from app.models.feedback import Feedback
from app.models.leaderboard import LeaderboardEntry
from app.schemas.leaderboard import DashboardStats

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/dashboard", tags=["dashboard"])


@router.get("", response_model=DashboardStats)
async def get_dashboard(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> dict:
    total_submissions = db.query(Submission).filter(Submission.user_id == current_user.id).count()
    completed = (
        db.query(Submission)
        .filter(Submission.user_id == current_user.id, Submission.status == SubmissionStatus.completed)
        .count()
    )
    avg_score_result = (
        db.query(func.avg(Feedback.score))
        .join(Submission)
        .filter(Submission.user_id == current_user.id)
        .scalar()
    )
    avg_score = float(avg_score_result or 0)
    entry = db.query(LeaderboardEntry).filter(LeaderboardEntry.user_id == current_user.id).first()
    total_points = entry.total_points if entry else 0
    rank = None
    if entry:
        rank = db.query(LeaderboardEntry).filter(LeaderboardEntry.total_points > entry.total_points).count() + 1
    return {
        "total_submissions": total_submissions,
        "completed_submissions": completed,
        "average_score": round(avg_score, 1),
        "total_points": total_points,
        "rank": rank,
    }

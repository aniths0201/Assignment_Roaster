import logging
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session, joinedload
from app.database import get_db
from app.auth.dependencies import get_current_user
from app.models.user import User
from app.models.leaderboard import LeaderboardEntry
from app.schemas.leaderboard import LeaderboardEntryResponse

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/leaderboard", tags=["leaderboard"])


@router.get("", response_model=list[LeaderboardEntryResponse])
async def get_leaderboard(
    limit: int = 50,
    db: Session = Depends(get_db),
) -> list[dict]:
    entries = (
        db.query(LeaderboardEntry)
        .options(joinedload(LeaderboardEntry.user))
        .order_by(LeaderboardEntry.total_points.desc())
        .limit(limit)
        .all()
    )
    result = []
    for rank, entry in enumerate(entries, start=1):
        result.append({
            "rank": rank,
            "user_id": entry.user_id,
            "full_name": entry.user.full_name,
            "github_username": entry.user.github_username,
            "total_points": entry.total_points,
            "submission_count": entry.submission_count,
            "average_score": entry.average_score,
            "updated_at": entry.updated_at,
        })
    return result


@router.get("/me", response_model=LeaderboardEntryResponse)
async def my_rank(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> dict:
    entry = db.query(LeaderboardEntry).filter(LeaderboardEntry.user_id == current_user.id).first()
    if not entry:
        return {
            "rank": None,
            "user_id": current_user.id,
            "full_name": current_user.full_name,
            "github_username": current_user.github_username,
            "total_points": 0,
            "submission_count": 0,
            "average_score": 0.0,
        }
    rank_count = (
        db.query(LeaderboardEntry)
        .filter(LeaderboardEntry.total_points > entry.total_points)
        .count()
    )
    return {
        "rank": rank_count + 1,
        "user_id": entry.user_id,
        "full_name": current_user.full_name,
        "github_username": current_user.github_username,
        "total_points": entry.total_points,
        "submission_count": entry.submission_count,
        "average_score": entry.average_score,
        "updated_at": entry.updated_at,
    }

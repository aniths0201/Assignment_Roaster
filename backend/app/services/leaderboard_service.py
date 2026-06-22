import logging
from sqlalchemy.orm import Session
from app.models.leaderboard import LeaderboardEntry

logger = logging.getLogger(__name__)


def update_leaderboard(db: Session, user_id: int, new_points: int, new_score: int) -> None:
    entry = db.query(LeaderboardEntry).filter(LeaderboardEntry.user_id == user_id).first()
    if entry:
        total_submissions = entry.submission_count + 1
        running_avg = (entry.average_score * entry.submission_count + new_score) / total_submissions
        entry.total_points += new_points
        entry.submission_count = total_submissions
        entry.average_score = round(running_avg, 2)
    else:
        entry = LeaderboardEntry(
            user_id=user_id,
            total_points=new_points,
            submission_count=1,
            average_score=float(new_score),
        )
        db.add(entry)
    db.commit()
    logger.info("Leaderboard updated for user %d: +%d points, avg_score=%.1f", user_id, new_points, entry.average_score)

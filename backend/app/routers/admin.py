import logging
from fastapi import APIRouter, Depends, HTTPException, BackgroundTasks
from sqlalchemy.orm import Session
from app.database import get_db
from app.auth.dependencies import require_admin
from app.models.user import User
from app.models.submission import Submission, SubmissionStatus
from app.models.leaderboard import LeaderboardEntry
from app.schemas.user import UserResponse
from app.schemas.submission import SubmissionResponse
from app.background.tasks import process_submission

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/admin", tags=["admin"])


@router.get("/users", response_model=list[UserResponse])
async def list_users(
    skip: int = 0,
    limit: int = 50,
    db: Session = Depends(get_db),
    _: User = Depends(require_admin),
) -> list[User]:
    return db.query(User).offset(skip).limit(limit).all()


@router.put("/users/{user_id}", response_model=UserResponse)
async def update_user(
    user_id: int,
    is_active: bool | None = None,
    is_admin: bool | None = None,
    db: Session = Depends(get_db),
    _: User = Depends(require_admin),
) -> User:
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    if is_active is not None:
        user.is_active = is_active
    if is_admin is not None:
        user.is_admin = is_admin
    db.commit()
    db.refresh(user)
    logger.info("Admin updated user %d: is_active=%s is_admin=%s", user_id, is_active, is_admin)
    return user


@router.get("/submissions", response_model=list[SubmissionResponse])
async def list_all_submissions(
    skip: int = 0,
    limit: int = 50,
    status: str | None = None,
    db: Session = Depends(get_db),
    _: User = Depends(require_admin),
) -> list[Submission]:
    query = db.query(Submission)
    if status:
        query = query.filter(Submission.status == status)
    return query.order_by(Submission.submitted_at.desc()).offset(skip).limit(limit).all()


@router.post("/submissions/{submission_id}/retry")
async def retry_submission(
    submission_id: int,
    background_tasks: BackgroundTasks,
    db: Session = Depends(get_db),
    _: User = Depends(require_admin),
) -> dict:
    submission = db.query(Submission).filter(Submission.id == submission_id).first()
    if not submission:
        raise HTTPException(status_code=404, detail="Submission not found")
    submission.status = SubmissionStatus.pending
    db.commit()
    background_tasks.add_task(process_submission, submission_id)
    return {"message": f"Submission {submission_id} queued for retry"}


@router.delete("/leaderboard")
async def reset_leaderboard(
    db: Session = Depends(get_db),
    _: User = Depends(require_admin),
) -> dict:
    db.query(LeaderboardEntry).update({"total_points": 0, "submission_count": 0, "average_score": 0.0, "rank": None})
    db.commit()
    logger.info("Leaderboard reset by admin")
    return {"message": "Leaderboard reset successfully"}


@router.get("/stats")
async def platform_stats(
    db: Session = Depends(get_db),
    _: User = Depends(require_admin),
) -> dict:
    total_users = db.query(User).count()
    total_submissions = db.query(Submission).count()
    completed_submissions = db.query(Submission).filter(Submission.status == SubmissionStatus.completed).count()
    failed_submissions = db.query(Submission).filter(Submission.status == SubmissionStatus.failed).count()
    return {
        "total_users": total_users,
        "total_submissions": total_submissions,
        "completed_submissions": completed_submissions,
        "failed_submissions": failed_submissions,
    }

import logging
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session, joinedload
from app.database import get_db
from app.auth.dependencies import get_current_user
from app.models.user import User
from app.models.submission import Submission
from app.models.feedback import Feedback
from app.schemas.feedback import FeedbackResponse, SubmissionWithFeedback
from app.schemas.submission import SubmissionResponse

logger = logging.getLogger(__name__)
router = APIRouter(tags=["feedback"])


@router.get("/submissions/{submission_id}/feedback", response_model=SubmissionWithFeedback)
async def get_feedback(
    submission_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> dict:
    submission = (
        db.query(Submission)
        .options(joinedload(Submission.feedback))
        .filter(Submission.id == submission_id)
        .first()
    )
    if not submission:
        raise HTTPException(status_code=404, detail="Submission not found")
    if submission.user_id != current_user.id and not current_user.is_admin:
        raise HTTPException(status_code=403, detail="Access denied")
    return {
        "submission": submission,
        "feedback": submission.feedback,
    }

import logging
import re
from fastapi import APIRouter, Depends, BackgroundTasks, HTTPException
from sqlalchemy.orm import Session
from app.database import get_db
from app.auth.dependencies import get_current_user, get_current_user_optional
from app.models.user import User
from app.models.submission import Submission, SubmissionStatus
from app.schemas.submission import SubmissionCreate, SubmissionResponse, SubmissionStatusResponse
from app.background.tasks import process_submission

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/submissions", tags=["submissions"])

GITHUB_URL_PATTERN = re.compile(r"^https://github\.com/[\w.\-]+/[\w.\-]+$")


def parse_repo_name(github_url: str) -> str:
    parts = github_url.rstrip("/").split("/")
    return f"{parts[-2]}/{parts[-1]}"


@router.post("", response_model=SubmissionResponse, status_code=202)
async def create_submission(
    data: SubmissionCreate,
    background_tasks: BackgroundTasks,
    db: Session = Depends(get_db),
    current_user: User | None = Depends(get_current_user_optional),
) -> Submission:
    submission = Submission(
        user_id=current_user.id if current_user else None,
        github_url=data.github_url,
        repo_name=parse_repo_name(data.github_url),
        submitter_name=data.submitter_name,
        submitter_email=data.submitter_email,
        status=SubmissionStatus.pending,
    )
    db.add(submission)
    db.commit()
    db.refresh(submission)
    background_tasks.add_task(process_submission, submission.id)
    logger.info("Submission created: id=%d url=%s", submission.id, submission.github_url)
    return submission


@router.get("", response_model=list[SubmissionResponse])
async def list_submissions(
    skip: int = 0,
    limit: int = 20,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> list[Submission]:
    return (
        db.query(Submission)
        .filter(Submission.user_id == current_user.id)
        .order_by(Submission.submitted_at.desc())
        .offset(skip)
        .limit(limit)
        .all()
    )


@router.get("/{submission_id}", response_model=SubmissionResponse)
async def get_submission(
    submission_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> Submission:
    submission = db.query(Submission).filter(Submission.id == submission_id).first()
    if not submission:
        raise HTTPException(status_code=404, detail="Submission not found")
    if submission.user_id != current_user.id and not current_user.is_admin:
        raise HTTPException(status_code=403, detail="Access denied")
    return submission


@router.get("/{submission_id}/status", response_model=SubmissionStatusResponse)
async def get_submission_status(
    submission_id: int,
    db: Session = Depends(get_db),
    current_user: User | None = Depends(get_current_user_optional),
) -> Submission:
    submission = db.query(Submission).filter(Submission.id == submission_id).first()
    if not submission:
        raise HTTPException(status_code=404, detail="Submission not found")
    return submission

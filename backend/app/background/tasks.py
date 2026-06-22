import logging
from sqlalchemy.orm import Session
from app.database import SessionLocal
from app.models.submission import Submission, SubmissionStatus
from app.models.feedback import Feedback
from app.services.github_service import fetch_repo_contents
from app.services.ai_service import generate_feedback
from app.services.leaderboard_service import update_leaderboard
from app.services.email_service import send_submission_confirmation, send_feedback_ready

logger = logging.getLogger(__name__)


async def process_submission(submission_id: int) -> None:
    db: Session = SessionLocal()
    try:
        submission = db.query(Submission).filter(Submission.id == submission_id).first()
        if not submission:
            logger.error("Submission %d not found for processing", submission_id)
            return

        submission.status = SubmissionStatus.processing
        db.commit()
        logger.info("Processing submission %d: %s", submission_id, submission.github_url)

        send_submission_confirmation(submission.submitter_email, submission.submitter_name, submission.repo_name)

        repo_data = await fetch_repo_contents(submission.github_url)
        result = await generate_feedback(repo_data)

        feedback = Feedback(
            submission_id=submission.id,
            roast_text=result.roast,
            highlights=result.highlights,
            score=result.score,
            leaderboard_points=result.leaderboard_points,
            ai_model_used=result.ai_model_used,
            processing_time_ms=result.processing_time_ms,
        )
        db.add(feedback)

        if submission.user_id:
            update_leaderboard(db, submission.user_id, result.leaderboard_points, result.score)

        submission.status = SubmissionStatus.completed
        db.commit()
        logger.info("Submission %d completed: score=%d points=%d", submission_id, result.score, result.leaderboard_points)

        send_feedback_ready(submission.submitter_email, submission.submitter_name, submission.repo_name, result.score, submission.id)

    except Exception as e:
        logger.error("Failed to process submission %d: %s", submission_id, e, exc_info=True)
        try:
            submission = db.query(Submission).filter(Submission.id == submission_id).first()
            if submission:
                submission.status = SubmissionStatus.failed
                db.commit()
        except Exception as inner_e:
            logger.error("Failed to mark submission as failed: %s", inner_e)
    finally:
        db.close()

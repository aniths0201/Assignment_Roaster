from pydantic import BaseModel
from datetime import datetime
from typing import Optional
from app.schemas.submission import SubmissionResponse


class Highlight(BaseModel):
    title: str
    description: str


class FeedbackResponse(BaseModel):
    id: int
    submission_id: int
    roast_text: str
    highlights: list[Highlight]
    score: int
    leaderboard_points: int
    ai_model_used: str
    processing_time_ms: Optional[int] = None
    created_at: datetime

    model_config = {"from_attributes": True}


class SubmissionWithFeedback(BaseModel):
    submission: SubmissionResponse
    feedback: Optional[FeedbackResponse] = None

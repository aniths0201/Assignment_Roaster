from pydantic import BaseModel
from datetime import datetime
from typing import Optional


class LeaderboardEntryResponse(BaseModel):
    rank: Optional[int] = None
    user_id: int
    full_name: str
    github_username: Optional[str] = None
    total_points: int
    submission_count: int
    average_score: float
    updated_at: Optional[datetime] = None

    model_config = {"from_attributes": True}


class DashboardStats(BaseModel):
    total_submissions: int
    completed_submissions: int
    average_score: float
    total_points: int
    rank: Optional[int] = None

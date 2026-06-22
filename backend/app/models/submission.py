import enum
from sqlalchemy import Column, Integer, String, DateTime, ForeignKey, Enum, Index
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.database import Base
from app.models.base import TimestampMixin


class SubmissionStatus(str, enum.Enum):
    pending = "pending"
    processing = "processing"
    completed = "completed"
    failed = "failed"


class Submission(Base, TimestampMixin):
    __tablename__ = "submissions"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="SET NULL"), nullable=True)
    github_url = Column(String(500), nullable=False)
    repo_name = Column(String(200), nullable=False)
    submitter_name = Column(String(100), nullable=False)
    submitter_email = Column(String(255), nullable=False)
    status = Column(Enum(SubmissionStatus), default=SubmissionStatus.pending, nullable=False)
    submitted_at = Column(DateTime(timezone=True), server_default=func.now())

    user = relationship("User", back_populates="submissions")
    feedback = relationship("Feedback", back_populates="submission", uselist=False, cascade="all, delete-orphan")

    __table_args__ = (
        Index("ix_submissions_user_status", "user_id", "status"),
    )

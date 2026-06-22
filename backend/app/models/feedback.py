from sqlalchemy import Column, Integer, Text, JSON, Float, ForeignKey, String
from sqlalchemy.orm import relationship
from app.database import Base
from app.models.base import TimestampMixin


class Feedback(Base, TimestampMixin):
    __tablename__ = "feedback"

    id = Column(Integer, primary_key=True, index=True)
    submission_id = Column(Integer, ForeignKey("submissions.id", ondelete="CASCADE"), unique=True, nullable=False)
    roast_text = Column(Text, nullable=False)
    highlights = Column(JSON, nullable=False, default=list)
    score = Column(Integer, nullable=False)
    leaderboard_points = Column(Integer, nullable=False, default=25)
    ai_model_used = Column(String(100), nullable=False)
    processing_time_ms = Column(Integer, nullable=True)

    submission = relationship("Submission", back_populates="feedback")

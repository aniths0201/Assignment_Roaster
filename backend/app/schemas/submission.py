from pydantic import BaseModel, EmailStr, field_validator
from datetime import datetime
from typing import Optional
import re

GITHUB_URL_PATTERN = re.compile(r"^https://github\.com/[\w.\-]+/[\w.\-]+$")


class SubmissionCreate(BaseModel):
    github_url: str
    submitter_name: str
    submitter_email: EmailStr

    @field_validator("github_url")
    @classmethod
    def validate_github_url(cls, v: str) -> str:
        if not GITHUB_URL_PATTERN.match(v.rstrip("/")):
            raise ValueError("Must be a valid GitHub repository URL (https://github.com/owner/repo)")
        return v.rstrip("/")

    @field_validator("submitter_name")
    @classmethod
    def validate_name(cls, v: str) -> str:
        if len(v.strip()) < 2:
            raise ValueError("Name must be at least 2 characters")
        return v.strip()


class SubmissionResponse(BaseModel):
    id: int
    github_url: str
    repo_name: str
    submitter_name: str
    submitter_email: str
    status: str
    submitted_at: datetime

    model_config = {"from_attributes": True}


class SubmissionStatusResponse(BaseModel):
    id: int
    status: str
    submitted_at: datetime

    model_config = {"from_attributes": True}

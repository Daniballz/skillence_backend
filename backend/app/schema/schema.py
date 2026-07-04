from datetime import datetime
from typing import Optional
from uuid import UUID

from pydantic import BaseModel, EmailStr, Field

from app.models.models import CompletionStatus, GradesStatus, SupportedCohorts, UserRole


class UserCreate(BaseModel):
    username: str
    password: str
    email: EmailStr
    role: UserRole
    remember_me: bool = False


class UserLogin(BaseModel):
    email: EmailStr
    password: str
    remember_me: bool = False


class UserJWT(BaseModel):
    sub: str
    role: UserRole


# Cohorts
class CohortCreate(BaseModel):
    name: SupportedCohorts
    description: str = Field(max_length=255)


class CohortUpdate(BaseModel):
    name: Optional[SupportedCohorts]
    description: Optional[str] = Field(max_length=400)


# Curriculum
class CurriculumCreate(BaseModel):
    cohort_id: UUID
    title: str
    description: str = Field(max_length=400)


class CurriculumUpdate(BaseModel):
    title: Optional[str]
    description: Optional[str] = Field(max_length=400)
    completion_status: Optional[CompletionStatus]


# Assignment
class AssignmentCreate(BaseModel):
    curriculum_id: UUID
    title: str
    description: str
    deadline: datetime


# Submission
class SubmissionCreate(BaseModel):
    assignment_id: UUID
    title: str
    submission: str


# Grade
class GradeCreate(BaseModel):
    submission_id: UUID
    status: GradesStatus
    score: int = Field(le=10, ge=0)
    feedback: Optional[str]


# Solutions
class SolutionCreate(BaseModel):
    assignment_id: UUID
    content: str

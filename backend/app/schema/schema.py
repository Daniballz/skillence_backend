from pydantic import BaseModel, EmailStr, Field

from app.models.models import SupportedCohorts, UserRole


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
    name: SupportedCohorts | None
    description: str | None = Field(max_length=255)


class CohortEnroll(BaseModel):
    name: SupportedCohorts

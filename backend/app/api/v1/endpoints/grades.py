from uuid import UUID

from fastapi import APIRouter, HTTPException, Request
from starlette.status import HTTP_403_FORBIDDEN

from app.api.v1.dependencies import current_user, session_deps
from app.core.rate_limit import limiter
from app.models.models import UserRole
from app.schema.schema import GradeCreate
from app.services.grades_management import GradesService

grade_router = APIRouter(prefix="/grade", tags=["Grades"])


@grade_router.post("/create")
@limiter.limit("5/minute")
async def create_grade(
    request: Request, form_data: GradeCreate, user_jwt: current_user, db: session_deps
):
    if user_jwt.role != UserRole.tutor:
        raise HTTPException(
            status_code=HTTP_403_FORBIDDEN,
            detail="You have no permission to this route",
        )

    grades_service = GradesService(db)

    await grades_service.create_grade(form_data)

    return {"success": True, "message": "Grade created successfully"}


@grade_router.delete("/delete/{grade_id}")
@limiter.limit("5/minute")
async def delete_grade(
    request: Request, grade_id: UUID, user_jwt: current_user, db: session_deps
):
    if user_jwt.role != UserRole.tutor:
        raise HTTPException(
            status_code=HTTP_403_FORBIDDEN,
            detail="You have no permission to this route",
        )

    grades_service = GradesService(db)

    await grades_service.delete_grade(grade_id)

    return None

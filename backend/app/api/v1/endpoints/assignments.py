from uuid import UUID

from fastapi import APIRouter, HTTPException, Request
from starlette.status import HTTP_403_FORBIDDEN

from app.api.v1.dependencies import current_user, session_deps
from app.core.rate_limit import limiter
from app.models.models import UserRole
from app.schema.schema import AssignmentCreate
from app.services.assignment_management import AssignmentService

assignment_router = APIRouter(prefix="/assignment", tags=["Assignments"])


@assignment_router.post("/create")
@limiter.limit("5/minute")
async def create_assignment(
    request: Request,
    db: session_deps,
    user_jwt: current_user,
    form_data: AssignmentCreate,
):
    if user_jwt.role != UserRole.tutor:
        raise HTTPException(
            status_code=HTTP_403_FORBIDDEN,
            detail="You have no permission to this route",
        )

    assignment_service = AssignmentService(db)

    await assignment_service.create_assignment(form_data)

    return {
        "success": True,
        "message": "Created assignment successfully for this cohort",
    }


@assignment_router.get("/read")
@limiter.limit("5/minute")
async def read_assignment(
    request: Request, db: session_deps, user_jwt: current_user, cohort_id: UUID
):
    assignment_service = AssignmentService(db)

    data = await assignment_service.read_assignment(cohort_id)

    return {
        "success": True,
        "assignments": data,
    }


@assignment_router.get("/read/{assignment_id}")
@limiter.limit("5/minute")
async def read_assignment_info(
    request: Request, db: session_deps, user_jwt: current_user, assignment_id: UUID
):
    assignment_service = AssignmentService(db)

    data = await assignment_service.read_assignment_info(
        assignment_id, user_jwt.role, UUID(user_jwt.sub)
    )

    return {
        "success": True,
        "assignment": data,
    }


@assignment_router.delete("/delete/{assignment_id}")
@limiter.limit("5/minute")
async def delete_assignment(
    request: Request, db: session_deps, user_jwt: current_user, assignment_id: UUID
):
    assignment_service = AssignmentService(db)
    await assignment_service.delete_assignment(assignment_id)

    return None

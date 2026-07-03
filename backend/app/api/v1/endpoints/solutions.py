from fastapi import APIRouter, HTTPException, Request
from starlette.status import HTTP_403_FORBIDDEN

from app.api.v1.dependencies import current_user, session_deps
from app.core.rate_limit import limiter
from app.models.models import UserRole
from app.schema.schema import GradeCreate, SolutionCreate
from app.services.grades_management import GradesService
from app.services.solution_managment import SolutionService

solution_router = APIRouter(prefix="/solution", tags=["Solutions"])


@solution_router.post("/create")
@limiter.limit("5/minute")
async def create_solution(
    request: Request,
    form_data: SolutionCreate,
    user_jwt: current_user,
    db: session_deps,
):
    if user_jwt.role != UserRole.tutor:
        raise HTTPException(
            status_code=HTTP_403_FORBIDDEN,
            detail="You have no permission to this route",
        )

    solution_service = SolutionService(db)

    await solution_service.create_solution(form_data)

    return {"success": True, "message": "Solution created successfully"}


@solution_router.delete("/delete/{solution_id}")
@limiter.limit("5/minute")
async def delete_solution(
    request: Request, solution_id: str, user_jwt: current_user, db: session_deps
):
    if user_jwt.role != UserRole.tutor:
        raise HTTPException(
            status_code=HTTP_403_FORBIDDEN,
            detail="You have no permission to this route",
        )

    solution_service = SolutionService(db)

    await solution_service.delete_solution(solution_id)

    return None

from fastapi import APIRouter, HTTPException, Request
from sqlmodel import select
from starlette.status import HTTP_401_UNAUTHORIZED

from app.api.v1.dependencies import current_user, session_deps
from app.api.v1.endpoints.assignments import assignment_router
from app.api.v1.endpoints.auth import auth_router
from app.api.v1.endpoints.cohorts import cohort_router
from app.api.v1.endpoints.curriculum import curriculum_router
from app.api.v1.endpoints.grades import grade_router
from app.api.v1.endpoints.solutions import solution_router
from app.api.v1.endpoints.submissions import submission_router
from app.core.rate_limit import limiter
from app.models.models import Users

api_router = APIRouter(prefix="/api/v1")
api_router.include_router(auth_router)
api_router.include_router(cohort_router)
api_router.include_router(curriculum_router)
api_router.include_router(assignment_router)
api_router.include_router(submission_router)
api_router.include_router(grade_router)
api_router.include_router(solution_router)


@api_router.post("/me")
@limiter.limit("20/minute")
async def me(request: Request, user_jwt: current_user, db: session_deps):
    user = await db.exec(select(Users).where(user_jwt.sub == Users.id))
    user = user.first()

    if not user:
        raise HTTPException(
            status_code=HTTP_401_UNAUTHORIZED, detail="Not authenticated"
        )

    return {
        "id": user.id,
        "username": user.username,
        "email": user.email,
        "role": user.role,
    }

from uuid import UUID

from fastapi import APIRouter, HTTPException, Request
from starlette.status import HTTP_403_FORBIDDEN

from app.api.v1.dependencies import current_user, session_deps
from app.core.rate_limit import limiter
from app.models.models import UserRole
from app.schema.schema import SubmissionCreate
from app.services.submission_management import SubmissionService

submission_router = APIRouter(prefix="/submission", tags=["Submissions"])


@submission_router.post("/create")
@limiter.limit("5/minute")
async def create_submission(
    request: Request,
    user_jwt: current_user,
    form_data: SubmissionCreate,
    db: session_deps,
):
    submission_service = SubmissionService(db)

    if user_jwt.role != UserRole.student:
        raise HTTPException(
            status_code=HTTP_403_FORBIDDEN,
            detail="You do not have permission to this route",
        )

    await submission_service.create_submission(form_data, user_jwt.sub)

    return {"success": True, "message": "Submitted successfully"}


@submission_router.get("/read")
@limiter.limit("5/minute")
async def read_submissions(request: Request, user_jwt: current_user, db: session_deps):
    submission_service = SubmissionService(db)

    if user_jwt.role != UserRole.student:
        raise HTTPException(
            status_code=HTTP_403_FORBIDDEN,
            detail="You do not have permission to this route",
        )

    data = await submission_service.read_submissions(user_jwt.sub)

    return {"success": True, "submissions": data}


@submission_router.get("/read/{submission_id}")
@limiter.limit("5/minute")
async def read_submission(
    request: Request, user_jwt: current_user, db: session_deps, submission_id: UUID
):
    submission_service = SubmissionService(db)

    data = await submission_service.read_submission_info(submission_id)

    return {"success": True, "submissions": data}


@submission_router.delete("/delete/{submission_id}")
@limiter.limit("5/minute")
async def delete_submission(
    request: Request, db: session_deps, user_jwt: current_user, submission_id: UUID
):

    if user_jwt.role != UserRole.student:
        raise HTTPException(
            status_code=HTTP_403_FORBIDDEN,
            detail="You do not have permission to this route",
        )

    submission_service = SubmissionService(db)
    await submission_service.delete_submission(submission_id)

    return None

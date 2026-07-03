from fastapi import APIRouter, HTTPException, Request
from starlette.status import HTTP_400_BAD_REQUEST, HTTP_403_FORBIDDEN

from app.api.v1.dependencies import current_user, session_deps
from app.core.rate_limit import limiter
from app.models.models import UserRole
from app.schema.schema import CurriculumCreate, CurriculumUpdate
from app.services.curriculum_management import CurriculumService

curriculum_router = APIRouter(prefix="/curriculum", tags=["Curriculum"])

# CRUD


@curriculum_router.post("/create")
@limiter.limit("5/minute")
async def create_curriculum(
    request: Request,
    form_data: CurriculumCreate,
    db: session_deps,
    user_jwt: current_user,
):

    if user_jwt.role != UserRole.tutor:
        raise HTTPException(
            status_code=HTTP_403_FORBIDDEN,
            detail="You do not have permission to use this route",
        )

    curriculum_service = CurriculumService(db)

    await curriculum_service.create_curriculum(form_data)
    return {
        "success": True,
        "message": "Created curriculum for this cohort successfully",
    }


@curriculum_router.get("/read/{cohort_id}")
@limiter.limit("10/minute")
async def read_curriculum(
    request: Request,
    cohort_id: str,
    db: session_deps,
    user_jwt: current_user,
):
    curriculum_service = CurriculumService(db)

    data = await curriculum_service.read_curriculum_info(cohort_id)

    return {"success": True, "curriculum": data}


@curriculum_router.get("/read/{curriculum_id}")
@limiter.limit("10/minute")
async def read_curriculum(
    request: Request,
    curriculum_id: str,
    db: session_deps,
    user_jwt: current_user,
):
    curriculum_service = CurriculumService(db)

    data = await curriculum_service.read_curriculum_info(curriculum_id)

    return {"success": True, "curriculum": data}


@curriculum_router.patch("/patch/{curriculum_id}")
@limiter.limit("5/minute")
async def patch_curriculum(
    request: Request,
    curriculum_id: str,
    db: session_deps,
    user_jwt: current_user,
    form_data: CurriculumUpdate,
):
    if not form_data.title and not form_data.description:
        raise HTTPException(
            status_code=HTTP_400_BAD_REQUEST,
            detail="One of the field must have a value ",
        )

    if user_jwt.role != UserRole.tutor:
        raise HTTPException(
            status_code=HTTP_403_FORBIDDEN,
            detail="You do not have permission to this route",
        )
    curriculum_service = CurriculumService(db)
    await curriculum_service.patch_curriculum(curriculum_id, form_data)

    return {"success": True, "message": "Curriculum updated successfully"}


@curriculum_router.delete("/delete/{curriculum_id}")
@limiter.limit("20/minute")
async def delete_curriculum(
    request: Request, db: session_deps, user_jwt: current_user, curriculum_id: str
):
    if user_jwt.role != UserRole.tutor:
        raise HTTPException(
            status_code=HTTP_403_FORBIDDEN,
            detail="You do not have permission to this route",
        )

    cohort_service = CurriculumService(db)

    await cohort_service.delete_curriculum(curriculum_id)

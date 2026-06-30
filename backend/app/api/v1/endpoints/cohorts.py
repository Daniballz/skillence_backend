from fastapi import APIRouter, HTTPException, Request
from loguru import logger
from sqlalchemy.exc import IntegrityError
from starlette.status import (
    HTTP_400_BAD_REQUEST,
    HTTP_403_FORBIDDEN,
    HTTP_503_SERVICE_UNAVAILABLE,
)

from app.api.v1.dependencies import current_user, session_deps
from app.core.rate_limit import limiter
from app.models.models import UserRole
from app.schema.schema import CohortCreate, CohortEnroll, CohortUpdate
from app.services.cohort_management import CohortService

cohort_router = APIRouter(prefix="/cohorts", tags=["Cohorts"])


# create cohort by tutor only
@cohort_router.post("/create")
@limiter.limit("5/minute")
async def create_cohort(
    request: Request,
    db: session_deps,
    form_data: CohortCreate,
    user_jwt: current_user,
):
    if user_jwt.role != UserRole.tutor:
        raise HTTPException(
            status_code=HTTP_403_FORBIDDEN,
            detail="You do not have permission to this route",
        )

    cohort_service = CohortService(db)

    if await cohort_service.create_cohort(form_data, user_jwt.sub):
        return {"success": True, "message": "Cohort created successfully"}


# enroll into a cohort
@cohort_router.post("/enroll")
@limiter.limit("20/minute")
async def enroll_cohort(
    request: Request, db: session_deps, user_jwt: current_user, form_data: CohortEnroll
):
    if user_jwt.role != UserRole.student:
        raise HTTPException(
            status_code=HTTP_403_FORBIDDEN,
            detail="You do not have permission to this route",
        )

    cohort_service = CohortService(db)

    try:
        await cohort_service.enroll_cohort(form_data, user_jwt.sub)
        return {"success": True, "message": "Successfully enrolled into this cohort"}
    except IntegrityError:
        raise HTTPException(
            status_code=HTTP_403_FORBIDDEN,
            detail="You have enrolled into this course already",
        )

    except Exception as e:
        logger.error(f"An error has occurred {e}")
        raise HTTPException(
            status_code=HTTP_503_SERVICE_UNAVAILABLE,
            detail="Unable to enroll into this cohort, try again later.",
        )


# read list of cohorts enrolled or teaching
@cohort_router.get("/read")
@limiter.limit("20/minute")
async def read_cohort(
    request: Request,
    db: session_deps,
    user_jwt: current_user,
):
    cohort_service = CohortService(db)

    cohorts = await cohort_service.read_cohort(user_jwt.sub, user_jwt.role)

    return {
        "success": True,
        "cohorts": cohorts,
    }


@cohort_router.get("/read/{cohort_id}")
@limiter.limit("20/minute")
async def read_cohort_info(
    request: Request, db: session_deps, user_jwt: current_user, cohort_id: str
):
    cohort_service = CohortService(db)

    data = await cohort_service.read_cohort_info(user_jwt.sub, cohort_id, user_jwt.role)

    return {"success": True, "cohortInfo": data}


@cohort_router.patch("/patch/{cohort_id}")
@limiter.limit("20/minute")
async def patch_cohort(
    request: Request,
    db: session_deps,
    user_jwt: current_user,
    form_data: CohortUpdate,
    cohort_id: str,
):
    if not form_data.name and not form_data.description:
        raise HTTPException(
            status_code=HTTP_400_BAD_REQUEST,
            detail="One of the field must have a value ",
        )

    if user_jwt.role != UserRole.tutor:
        raise HTTPException(
            status_code=HTTP_403_FORBIDDEN,
            detail="You do not have permission to this route",
        )

    cohort_service = CohortService(db)
    await cohort_service.patch_cohort(cohort_id, form_data)

    return {"success": True, "message": "Cohort updated successfully"}


@cohort_router.delete("/delete/{cohort_id}")
@limiter.limit("20/minute")
async def delete_cohort(
    request: Request, db: session_deps, user_jwt: current_user, cohort_id: str
):
    if user_jwt.role != UserRole.tutor:
        raise HTTPException(
            status_code=HTTP_403_FORBIDDEN,
            detail="You do not have permission to this route",
        )

    cohort_service = CohortService(db)

    await cohort_service.delete_cohort(cohort_id)

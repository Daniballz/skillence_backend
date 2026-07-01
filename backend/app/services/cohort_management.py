from datetime import datetime, timezone
from uuid import UUID

from fastapi import HTTPException
from loguru import logger
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm.strategy_options import selectinload
from sqlmodel import select
from sqlmodel.ext.asyncio.session import AsyncSession
from starlette.status import (
    HTTP_403_FORBIDDEN,
    HTTP_404_NOT_FOUND,
    HTTP_501_NOT_IMPLEMENTED,
)

from app.models.models import (
    CohortEnrollment,
    Cohorts,
    SupportedCohorts,
    UserRole,
    Users,
)
from app.schema.schema import CohortCreate, CohortUpdate


class CohortService:
    def __init__(self, db: AsyncSession) -> None:
        self.db = db

    async def create_cohort(self, form_data: CohortCreate, user_id: str):
        try:
            cohort = Cohorts(
                name=form_data.name,
                description=form_data.description,
                tutor_id=UUID(user_id),
            )
            self.db.add(cohort)
            await self.db.commit()
            return True
        except IntegrityError as e:
            await self.db.rollback()
            error_msg = str(e.orig)

            if "tutor_id" in error_msg:
                raise HTTPException(
                    status_code=HTTP_403_FORBIDDEN,
                    detail="You are only allowed to create one cohort",
                )
            elif "name" in error_msg:
                raise HTTPException(
                    status_code=HTTP_403_FORBIDDEN,
                    detail="This cohort has been created already. Pick another",
                )
            else:
                raise HTTPException(
                    status_code=HTTP_501_NOT_IMPLEMENTED,
                    detail="Failed to create cohort",
                )

    async def enroll_cohort(self, cohort: SupportedCohorts, user_id: str):
        cohort_id = await self.db.exec(select(Cohorts.id).where(Cohorts.name == cohort))
        cohort_id = cohort_id.first()

        if not cohort_id:
            logger.error(f"Cohort id not found for the name {cohort}")
            raise HTTPException(
                status_code=HTTP_404_NOT_FOUND, detail="Such cohort does not exist"
            )

        # write cohort enrollment model
        cohort_enrollment = CohortEnrollment(
            cohort_id=cohort_id,
            student_id=UUID(user_id),
            enrolled_at=datetime.now(timezone.utc),
        )

        self.db.add(cohort_enrollment)
        await self.db.commit()

    async def read_cohort(self, user_id: str, user_role: UserRole):
        if user_role == UserRole.tutor:
            cohorts = await self.db.exec(
                select(Cohorts).where(Cohorts.tutor_id == user_id)
            )
            cohorts = cohorts.all()

            return list(
                map(
                    lambda c: {
                        "id": c.id,
                        "name": c.name,
                        "description": c.description,
                    },
                    cohorts,
                )
            )
        elif user_role == UserRole.student:
            user = await self.db.exec(
                select(Users)
                .where(Users.id == user_id)
                .options(selectinload(getattr(Users, "student_cohorts")))
            )
            user = user.first()

            if not user:
                logger.error(
                    "user not found while trying to return list of enrolled cohorts"
                )
                raise HTTPException(
                    status_code=HTTP_404_NOT_FOUND, detail="User not found"
                )

            if not user.student_cohorts:
                return []
            return list(
                map(
                    lambda c: {
                        "id": c.id,
                        "name": c.name,
                        "description": c.description,
                    },
                    user.student_cohorts,
                )
            )

    async def read_cohort_info(self, user_id: str, cohort_id: str, user_role: UserRole):
        cohort = await self.db.exec(
            select(Cohorts)
            .where(Cohorts.id == cohort_id)
            .options(
                selectinload(
                    getattr(Cohorts, "curriculum"),
                ),
                selectinload(getattr(Cohorts, "students")),
                selectinload(getattr(Cohorts, "tutor")),
            )
        )
        cohort = cohort.first()
        if not cohort:
            raise HTTPException(
                status_code=HTTP_404_NOT_FOUND, detail="Cohort not found"
            )
        if user_role == UserRole.tutor:
            return {
                "name": cohort.name,
                "description": cohort.description,
                "curriculum": list(
                    map(
                        lambda c: {
                            "id": c.id,
                            "title": c.title,
                            "description": c.description,
                            "completionStatus": c.completion_status,
                            "createdAt": c.created_at,
                        },
                        cohort.curriculum,
                    )
                )
                if cohort.curriculum
                else [],
                "studentsEnrolled": len(cohort.students) if cohort.students else 0,
            }
        elif user_role == UserRole.student:
            return {
                "name": cohort.name,
                "description": cohort.description,
                "curriculum": list(
                    map(
                        lambda c: {
                            "id": c.id,
                            "title": c.title,
                            "description": c.description,
                            "completionStatus": c.completion_status,
                            "createdAt": c.created_at,
                        },
                        cohort.curriculum,
                    )
                )
                if cohort.curriculum
                else [],
                "tutor": cohort.tutor.email,
            }

    async def patch_cohort(self, cohort_id: str, form_data: CohortUpdate):
        cohort = await self.db.exec(select(Cohorts).where(Cohorts.id == cohort_id))
        cohort = cohort.first()

        if not cohort:
            raise HTTPException(
                status_code=HTTP_404_NOT_FOUND, detail="Cohort not found"
            )

        update_data = form_data.model_dump(exclude_unset=True)

        cohort.sqlmodel_update(update_data)
        try:
            self.db.add(cohort)
            await self.db.commit()
        except IntegrityError:
            raise HTTPException(
                status_code=HTTP_403_FORBIDDEN,
                detail="Cohort already exist. Pick another",
            )

    async def delete_cohort(self, cohort_id: str):
        cohort = await self.db.exec(select(Cohorts).where(Cohorts.id == cohort_id))
        cohort = cohort.first()

        if not cohort:
            raise HTTPException(
                status_code=HTTP_404_NOT_FOUND, detail="Cohort not found"
            )

        await self.db.delete(cohort)
        await self.db.commit()

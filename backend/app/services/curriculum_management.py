from datetime import datetime, timezone
from uuid import UUID

from fastapi import HTTPException
from sqlalchemy.orm import selectinload
from sqlmodel import select
from sqlmodel.ext.asyncio.session import AsyncSession
from starlette.status import HTTP_404_NOT_FOUND

from app.models.models import CompletionStatus, Curriculum
from app.schema.schema import CurriculumCreate, CurriculumUpdate


class CurriculumService:
    def __init__(self, db: AsyncSession) -> None:
        self.db = db

    async def create_curriculum(self, form_data: CurriculumCreate):
        new_curriculum = Curriculum(
            cohort_id=form_data.cohort_id,
            title=form_data.title,
            description=form_data.description,
            completion_status=CompletionStatus.pending,
            created_at=datetime.now(timezone.utc),
        )

        self.db.add(new_curriculum)
        await self.db.commit()

    async def read_curriculum(self, cohort_id: str):
        curriculum = await self.db.exec(
            select(Curriculum).where(Curriculum.cohort_id == UUID(cohort_id))
        )

        curriculum = curriculum.all()

        if not curriculum:
            raise HTTPException(
                status_code=HTTP_404_NOT_FOUND,
                detail="Curriculum not found for this cohort",
            )

        result = map(
            lambda c: {
                "id": c.id,
                "cohortId": c.cohort_id,
                "title": c.title,
                "description": c.description,
                "completionStatus": c.completion_status,
                "createdAt": c.created_at,
            },
            curriculum,
        )
        return list(result)

    async def read_curriculum_info(self, curriculum_id: str):
        curriculum = await self.db.exec(
            select(Curriculum)
            .where(Curriculum.id == UUID(curriculum_id))
            .options(selectinload(getattr(Curriculum, "assignments")))
        )

        curriculum = curriculum.first()

        if not curriculum:
            raise HTTPException(
                status_code=HTTP_404_NOT_FOUND, detail="Curriculum not found"
            )

        result = {
            "id": curriculum.id,
            "title": curriculum.title,
            "description": curriculum.description,
            "completionStatus": curriculum.completion_status,
            "createdAt": curriculum.created_at,
            "assignments": curriculum.assignments,
        }
        return result

    async def patch_curriculum(self, curriculum_id: str, form_data: CurriculumUpdate):
        curriculum = await self.db.exec(
            select(Curriculum).where(Curriculum.id == curriculum_id)
        )
        curriculum = curriculum.first()

        if not curriculum:
            raise HTTPException(
                status_code=HTTP_404_NOT_FOUND, detail="Curriculum not found"
            )

        update_data = form_data.model_dump(exclude_unset=True)

        curriculum.sqlmodel_update(update_data)
        self.db.add(curriculum)
        await self.db.commit()

    async def delete_curriculum(self, curriculum_id: str):
        curriculum = await self.db.exec(
            select(Curriculum).where(Curriculum.id == curriculum_id)
        )
        curriculum = curriculum.first()

        if not curriculum:
            raise HTTPException(
                status_code=HTTP_404_NOT_FOUND, detail="Curriculum not found"
            )

        await self.db.delete(curriculum)
        await self.db.commit()

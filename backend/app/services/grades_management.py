from uuid import UUID

from fastapi import HTTPException
from sqlmodel import select
from sqlmodel.ext.asyncio.session import AsyncSession
from starlette.status import HTTP_404_NOT_FOUND

from app.models.models import Grades
from app.schema.schema import GradeCreate


class GradesService:
    def __init__(self, db: AsyncSession) -> None:
        self.db = db

    async def create_grade(self, form_data: GradeCreate):
        new_grade = Grades(
            submission_id=form_data.submission_id,
            status=form_data.status,
            score=form_data.score,
            feedback=form_data.feedback,
        )

        self.db.add(new_grade)
        await self.db.commit()

    async def delete_grade(self, grade_id: UUID):
        grade = await self.db.exec(select(Grades).where(Grades.id == grade_id))

        grade = grade.first()

        if not grade:
            raise HTTPException(
                status_code=HTTP_404_NOT_FOUND, detail="Grade cannot be found"
            )

        await self.db.delete(grade)
        await self.db.commit()

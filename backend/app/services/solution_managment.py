from fastapi import HTTPException
from sqlmodel import select
from sqlmodel.ext.asyncio.session import AsyncSession
from starlette.status import HTTP_404_NOT_FOUND

from app.models.models import Grades, Solutions
from app.schema.schema import GradeCreate, SolutionCreate


class SolutionService:
    def __init__(self, db: AsyncSession) -> None:
        self.db = db

    async def create_solution(self, form_data: SolutionCreate):
        new_solution = Solutions(
            assignment_id=form_data.assignment_id, content=form_data.content
        )

        self.db.add(new_solution)
        await self.db.commit()

    async def delete_solution(self, solution_id):
        solution = await self.db.exec(
            select(Solutions).where(Solutions.id == solution_id)
        )

        solution = solution.first()

        if not solution:
            raise HTTPException(
                status_code=HTTP_404_NOT_FOUND, detail="Solution cannot be found"
            )

        await self.db.delete(solution)
        await self.db.commit()

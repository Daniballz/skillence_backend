from datetime import datetime, timezone
from uuid import UUID

from fastapi import HTTPException
from sqlalchemy.orm import selectinload
from sqlmodel import select
from sqlmodel.ext.asyncio.session import AsyncSession
from starlette.status import HTTP_404_NOT_FOUND

from app.models.models import Assignments, Curriculum, Submissions, UserRole
from app.schema.schema import AssignmentCreate


class AssignmentService:
    def __init__(self, db: AsyncSession) -> None:
        self.db = db

    async def create_assignment(self, form_data: AssignmentCreate):
        cohort_id = await self.db.exec(
            select(Curriculum.cohort_id).where(Curriculum.id == form_data.curriculum_id)
        )

        new_assignment = Assignments(
            title=form_data.title,
            description=form_data.description,
            curriculum_id=form_data.curriculum_id,
            cohort_id=cohort_id.one(),
            deadline=form_data.deadline,
            created_at=datetime.now(timezone.utc),
        )

        self.db.add(new_assignment)
        await self.db.commit()

    async def read_assignment(self, cohort_id: UUID):
        assignments = await self.db.exec(
            select(Assignments).where(Assignments.cohort_id == cohort_id)
        )

        assignments = assignments.all()

        if not assignments:
            raise HTTPException(
                status_code=HTTP_404_NOT_FOUND,
                detail="Assignments not found for this cohort",
            )

        result = map(
            lambda a: {
                "id": a.id,
                "cohortId": a.cohort_id,
                "curriculumId": a.curriculum_id,
                "title": a.title,
                "description": a.description,
                "deadline": a.deadline,
                "createdAt": a.created_at,
            },
            assignments,
        )
        return list(result)

    async def read_assignment_info(
        self, assignment_id: UUID, user_role: UserRole, user_id: UUID
    ):
        assignment = await self.db.exec(
            select(Assignments)
            .where(Assignments.id == assignment_id)
            .options(selectinload(getattr(Assignments, "submissions")))
            .options(selectinload(getattr(Assignments, "solution")))
        )
        assignment = assignment.first()

        if not assignment:
            raise HTTPException(
                status_code=HTTP_404_NOT_FOUND,
                detail="Assignment not found",
            )

        if user_role == UserRole.tutor:
            result = {
                "id": assignment.id,
                "title": assignment.title,
                "description": assignment.description,
                "deadline": assignment.deadline,
                "createdAt": assignment.created_at,
                "submission": list(
                    map(
                        lambda s: {
                            "id": s.id,
                            "title": s.title,
                            "submission": s.submission,
                            "submittedAt": s.submitted_at,
                        },
                        assignment.submissions,
                    )
                ),
                "solution": {
                    "id": assignment.solution.id,
                    "content": assignment.solution.content,
                }
                if assignment.solution
                else {},
            }
            return result

        elif user_role == UserRole.student:

            def student_data(s: Submissions):
                if s.student_id == user_id:
                    return {
                        "id": s.id,
                        "title": s.title,
                        "submission": s.submission,
                        "submittedAt": s.submitted_at,
                    }

            result = {
                "id": assignment.id,
                "title": assignment.title,
                "description": assignment.description,
                "deadline": assignment.deadline,
                "createdAt": assignment.created_at,
                "submission": list(
                    map(
                        student_data,
                        assignment.submissions,
                    )
                ),
                "solution": {
                    "id": assignment.solution.id,
                    "content": assignment.solution.content,
                }
                if assignment.solution
                else {},
            }
            return result

    async def delete_assignment(
        self,
        assignment_id: UUID,
    ):
        assignment = await self.db.exec(
            select(Assignments).where(Assignments.id == assignment_id)
        )
        assignment = assignment.first()

        if not assignment:
            raise HTTPException(
                status_code=HTTP_404_NOT_FOUND, detail="Assignment not found"
            )

        await self.db.delete(assignment)
        await self.db.commit()

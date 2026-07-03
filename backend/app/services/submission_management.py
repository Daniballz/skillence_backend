from datetime import datetime, timezone
from uuid import UUID

from fastapi import HTTPException
from sqlalchemy.orm import selectinload
from sqlmodel import select
from sqlmodel.ext.asyncio.session import AsyncSession
from starlette.status import HTTP_404_NOT_FOUND

from app.models.models import Assignments, Submissions, UserRole
from app.schema.schema import AssignmentCreate, SubmissionCreate


class SubmissionService:
    def __init__(self, db: AsyncSession) -> None:
        self.db = db

    async def create_submission(self, form_data: SubmissionCreate, user_id: str):
        new_submission = Submissions(
            assignment_id=form_data.assignment_id,
            student_id=UUID(user_id),
            title=form_data.title,
            submission=form_data.submission,
            submitted_at=datetime.now(timezone.utc),
        )

        self.db.add(new_submission)
        await self.db.commit()

    async def read_submissions(self, user_id: str):
        submissions = await self.db.exec(
            select(Submissions).where(Submissions.student_id == UUID(user_id))
        )
        submissions = submissions.all()

        if not submissions:
            raise HTTPException(
                status_code=HTTP_404_NOT_FOUND,
                detail="Submissions not found for this user",
            )

        result = map(
            lambda s: {
                "id": s.id,
                "title": s.title,
                "submission": s.submission,
                "submitted_at": s.submitted_at,
            },
            submissions,
        )
        return list(result)

    async def read_submission_info(self, submission_id: str):
        submission = await self.db.exec(
            select(Submissions)
            .where(Submissions.id == UUID(submission_id))
            .options(selectinload(getattr(Submissions, "grades")))
        )
        submission = submission.first()

        if not submission:
            raise HTTPException(
                status_code=HTTP_404_NOT_FOUND,
                detail="Submission not found",
            )

        result = {
            "id": submission.id,
            "title": submission.title,
            "submission": submission.submission,
            "submittedAt": submission.submitted_at,
            "grade": list(
                map(
                    lambda g: {
                        "id": g.id,
                        "score": g.score,
                        "status": g.status,
                        "feedback": g.feedback,
                    },
                    [submission.grade],
                ),
            ),
        }
        return result

    async def delete_submission(
        self,
        submission_id: str,
    ):
        submission = await self.db.exec(
            select(Submissions).where(Submissions.id == submission_id)
        )
        submission = submission.first()

        if not submission:
            raise HTTPException(
                status_code=HTTP_404_NOT_FOUND, detail="Submission not found"
            )

        await self.db.delete(submission)
        await self.db.commit()

from sqlmodel.ext.asyncio.session import AsyncSession


class CohortService:
    def __init__(self, db: AsyncSession) -> None:
        self.db = db

    def

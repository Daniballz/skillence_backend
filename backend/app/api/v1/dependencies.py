from typing import Annotated

from fastapi import Depends
from sqlmodel.ext.asyncio.session import AsyncSession

from app.core.database import init_async_db
from app.schema.schema import UserJWT
from app.services.authentication import get_current_user

session_deps = Annotated[AsyncSession, Depends(init_async_db)]

current_user = Annotated[UserJWT, Depends(get_current_user)]

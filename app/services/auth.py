from typing import Callable, Iterable, Optional
from fastapi import Depends, HTTPException, Request, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from app.models.base import get_db
from app.models.user import User, UserRole
from app.utils.security import decode_jwt_token


def _extract_bearer_token(request: Request) -> Optional[str]:
	header = request.headers.get("Authorization", "")
	if header.startswith("Bearer "):
		return header.split(" ", 1)[1]
	return None


async def get_current_user(request: Request, db: AsyncSession = Depends(get_db)) -> User:
	token = _extract_bearer_token(request)
	if not token:
		raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Missing access token")
	payload = decode_jwt_token(token)
	if not payload or payload.get("type") != "access":
		raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid token")
	user_id = payload.get("sub")
	res = await db.execute(select(User).where(User.id == user_id))
	user: Optional[User] = res.scalar_one_or_none()
	if not user or not user.is_active:
		raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Inactive or missing user")
	return user


def require_roles(allowed: Iterable[UserRole]) -> Callable:
	allowed_set = {r for r in allowed}
	async def dependency(user: User = Depends(get_current_user)) -> User:
		if user.role not in allowed_set:
			raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Insufficient role")
		return user
	return dependency

from fastapi import APIRouter, Depends
from app.services.auth import get_current_user, require_roles
from app.models.user import User, UserRole

router = APIRouter()

@router.get("/me")
async def me(user: User = Depends(get_current_user)):
	return {"id": user.id, "email": user.email, "role": user.role.value}

@router.get("/admin")
async def admin_area(user: User = Depends(require_roles([UserRole.admin]))):
	return {"message": "Admin access granted"}

@router.get("/analyst")
async def analyst_area(user: User = Depends(require_roles([UserRole.analyst, UserRole.admin]))):
	return {"message": "Analyst access granted"}

@router.get("/auditor")
async def auditor_area(user: User = Depends(require_roles([UserRole.auditor, UserRole.admin]))):
	return {"message": "Auditor access granted"}

from fastapi import APIRouter
from app.api.v1 import auth, security, protected

router = APIRouter()
router.include_router(auth.router, prefix="/v1/auth", tags=["auth"])
router.include_router(security.router, prefix="/v1/security", tags=["security"]) 
router.include_router(protected.router, prefix="/v1/protected", tags=["protected"])

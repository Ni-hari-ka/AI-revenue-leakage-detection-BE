from fastapi import APIRouter
from app.utils.security import generate_csrf_token

router = APIRouter()

@router.get("/csrf-token")
async def get_csrf():
	# For now, session id can be a static string or future: real session id
	token = generate_csrf_token("public-session")
	return {"csrf_token": token}

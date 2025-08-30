from fastapi import APIRouter

router = APIRouter()

@router.get("/start")
async def start_google_oauth():
	return {"url": "/oauth/google/callback?code=dummy"}

@router.get("/callback")
async def google_callback(code: str):
	return {"status": "ok", "provider": "google", "code": code}

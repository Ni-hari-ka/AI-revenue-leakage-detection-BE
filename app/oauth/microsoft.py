from fastapi import APIRouter

router = APIRouter()

@router.get("/start")
async def start_ms_oauth():
	return {"url": "/oauth/microsoft/callback?code=dummy"}

@router.get("/callback")
async def ms_callback(code: str):
	return {"status": "ok", "provider": "microsoft", "code": code}

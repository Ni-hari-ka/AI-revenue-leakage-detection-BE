from starlette.middleware.base import BaseHTTPMiddleware
from starlette.requests import Request
from starlette.responses import Response, JSONResponse
from typing import Callable
from app.utils.security import validate_csrf_token

SAFE_METHODS = {"GET", "HEAD", "OPTIONS", "TRACE"}

class CSRFMiddleware(BaseHTTPMiddleware):
	async def dispatch(self, request: Request, call_next: Callable):
		if request.method in SAFE_METHODS:
			return await call_next(request)
		token = request.headers.get("X-CSRF-Token")
		if not token or not validate_csrf_token(token):
			return JSONResponse({"detail": "Invalid or missing CSRF token"}, status_code=403)
		return await call_next(request)

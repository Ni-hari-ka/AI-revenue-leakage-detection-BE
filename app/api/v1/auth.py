from fastapi import APIRouter, Depends, Request, Response, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from typing import Optional
from app.models.base import get_db
from app.models.user import User, UserRole
from app.models.audit import AuditLog
from app.schemas.auth import SignUpRequest, LoginRequest, ForgotPasswordRequest, ResetPasswordRequest, AuthResponse, AuthContext
from app.utils.security import hash_password, verify_password, create_jwt_token, decode_jwt_token
from app.core.limiter import limiter

router = APIRouter()


@router.post("/signup", response_model=AuthResponse)
@limiter.limit("5/minute")
async def signup(req: Request, payload: SignUpRequest, db: AsyncSession = Depends(get_db)):
	ip = req.client.host if req.client else None
	existing = await db.execute(select(User).where(User.email == payload.email))
	if existing.scalar_one_or_none():
		await db.merge(AuditLog(event="signup_conflict", ip=ip, metadata={"email": payload.email}))
		await db.commit()
		return AuthResponse(success=False, context=AuthContext(ui_state="error", message="Email already registered", assistant_hint="Suggest login or password reset", route="/login"))

	role = UserRole(payload.role.title()) if payload.role and payload.role.title() in [r.value for r in UserRole] else UserRole.analyst
	user = User(email=payload.email, password_hash=hash_password(payload.password), role=role)
	db.add(user)
	await db.flush()
	await db.merge(AuditLog(user_id=user.id, event="signup_success", ip=ip))
	await db.commit()
	access = create_jwt_token(user.id, expires_minutes=30, token_type="access")
	refresh = create_jwt_token(user.id, expires_minutes=60 * 24 * 7, token_type="refresh")
	return AuthResponse(success=True, context=AuthContext(ui_state="success", message="Account created", route="/dashboard"), access_token=access, refresh_token=refresh, role=user.role.value)


@router.post("/login", response_model=AuthResponse)
@limiter.limit("10/minute")
async def login(req: Request, payload: LoginRequest, db: AsyncSession = Depends(get_db)):
	ip = req.client.host if req.client else None
	res = await db.execute(select(User).where(User.email == payload.email))
	user: Optional[User] = res.scalar_one_or_none()
	if not user or not verify_password(payload.password, user.password_hash):
		await db.merge(AuditLog(event="login_failed", ip=ip, metadata={"email": payload.email}))
		await db.commit()
		return AuthResponse(success=False, context=AuthContext(ui_state="error", message="Invalid credentials", assistant_hint="Offer password reset", route="/forgot"))

	user.last_login_ip = ip
	await db.merge(AuditLog(user_id=user.id, event="login_success", ip=ip))
	await db.commit()
	access = create_jwt_token(user.id, expires_minutes=30, token_type="access")
	refresh = create_jwt_token(user.id, expires_minutes=60 * 24 * 7, token_type="refresh")
	return AuthResponse(success=True, context=AuthContext(ui_state="success", message="Logged in", route="/dashboard"), access_token=access, refresh_token=refresh, role=user.role.value)


@router.post("/logout", response_model=AuthResponse)
async def logout(req: Request):
	return AuthResponse(success=True, context=AuthContext(ui_state="success", message="Logged out", route="/login"))


@router.post("/refresh", response_model=AuthResponse)
async def refresh_token(req: Request, response: Response):
	auth = req.headers.get("Authorization", "")
	if not auth.startswith("Bearer "):
		return AuthResponse(success=False, context=AuthContext(ui_state="error", message="Missing token"))
	token = auth.split(" ", 1)[1]
	payload = decode_jwt_token(token)
	if not payload or payload.get("type") != "refresh":
		return AuthResponse(success=False, context=AuthContext(ui_state="error", message="Invalid token"))
	new_access = create_jwt_token(payload["sub"], expires_minutes=30, token_type="access")
	return AuthResponse(success=True, context=AuthContext(ui_state="success", message="Token refreshed"), access_token=new_access)


@router.post("/forgot", response_model=AuthResponse)
@limiter.limit("5/minute")
async def forgot_password(req: Request, payload: ForgotPasswordRequest, db: AsyncSession = Depends(get_db)):
	ip = req.client.host if req.client else None
	await db.merge(AuditLog(event="password_forgot", ip=ip, metadata={"email": payload.email}))
	await db.commit()
	return AuthResponse(success=True, context=AuthContext(ui_state="success", message="If the email exists, a reset link will be sent."))


@router.post("/reset", response_model=AuthResponse)
async def reset_password(req: Request, payload: ResetPasswordRequest, db: AsyncSession = Depends(get_db)):
	ip = req.client.host if req.client else None
	await db.merge(AuditLog(event="password_reset_attempt", ip=ip))
	await db.commit()
	return AuthResponse(success=True, context=AuthContext(ui_state="success", message="Password reset", route="/login"))

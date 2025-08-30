from pydantic import BaseModel, EmailStr, Field
from typing import Optional, Literal

UIState = Literal["idle", "loading", "success", "error"]

class SignUpRequest(BaseModel):
	email: EmailStr
	password: str = Field(min_length=8, max_length=128)
	role: Optional[str] = Field(default="Analyst")

class LoginRequest(BaseModel):
	email: EmailStr
	password: str

class ForgotPasswordRequest(BaseModel):
	email: EmailStr

class ResetPasswordRequest(BaseModel):
	token: str
	new_password: str = Field(min_length=8, max_length=128)

class AuthContext(BaseModel):
	ui_state: UIState
	message: Optional[str] = None
	assistant_hint: Optional[str] = None
	route: Optional[str] = None

class AuthResponse(BaseModel):
	success: bool
	context: AuthContext
	access_token: Optional[str] = None
	refresh_token: Optional[str] = None
	role: Optional[str] = None

from datetime import datetime, timedelta, timezone
from typing import Optional
import jwt
from passlib.context import CryptContext
from itsdangerous import URLSafeTimedSerializer, BadSignature, SignatureExpired
from app.core.settings import settings

password_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


def hash_password(password: str) -> str:
	return password_context.hash(password)


def verify_password(password: str, password_hash: str) -> bool:
	return password_context.verify(password, password_hash)


def create_jwt_token(subject: str, expires_minutes: int, token_type: str = "access") -> str:
	expire = datetime.now(tz=timezone.utc) + timedelta(minutes=expires_minutes)
	payload = {"sub": subject, "type": token_type, "exp": expire}
	return jwt.encode(payload, settings.secret_key, algorithm=settings.jwt_algorithm)


def decode_jwt_token(token: str) -> Optional[dict]:
	try:
		return jwt.decode(token, settings.secret_key, algorithms=[settings.jwt_algorithm])
	except jwt.PyJWTError:
		return None


csrf_serializer = URLSafeTimedSerializer(settings.csrf_secret)


def generate_csrf_token(session_id: str) -> str:
	return csrf_serializer.dumps({"sid": session_id})


def validate_csrf_token(token: str, max_age: int = 3600) -> bool:
	try:
		data = csrf_serializer.loads(token, max_age=max_age)
		return "sid" in data
	except (BadSignature, SignatureExpired):
		return False

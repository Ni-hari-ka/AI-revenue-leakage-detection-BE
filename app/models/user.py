from sqlalchemy import Column, String, Boolean, DateTime, Enum
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.sql import func
import uuid
import enum
from app.models.base import Base

class UserRole(str, enum.Enum):
	admin = "Admin"
	analyst = "Analyst"
	auditor = "Auditor"

class User(Base):
	__tablename__ = "users"

	id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
	email = Column(String, unique=True, index=True, nullable=False)
	password_hash = Column(String, nullable=False)
	role = Column(Enum(UserRole), default=UserRole.analyst, nullable=False)
	is_active = Column(Boolean, default=True)
	is_oauth = Column(Boolean, default=False)
	created_at = Column(DateTime(timezone=True), server_default=func.now())
	updated_at = Column(DateTime(timezone=True), onupdate=func.now())
	last_login_at = Column(DateTime(timezone=True), nullable=True)
	last_login_ip = Column(String, nullable=True)

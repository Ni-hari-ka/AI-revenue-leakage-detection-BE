from sqlalchemy import Column, String, DateTime, JSON
from sqlalchemy.sql import func
from app.models.base import Base
import uuid

class AuditLog(Base):
	__tablename__ = "audit_logs"

	id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
	user_id = Column(String, index=True, nullable=True)
	event = Column(String, nullable=False)
	ip = Column(String, nullable=True)
	metadata = Column(JSON, nullable=True)
	created_at = Column(DateTime(timezone=True), server_default=func.now())

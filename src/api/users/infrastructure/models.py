from sqlalchemy import Column, Integer, String, DateTime, ForeignKey, Enum as SAEnum, Index
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from src.core.db.connection import Base
from datetime import timezone
import enum


class UserRole(enum.Enum):
    supervisor = 'supervisor'
    acuicultor = 'acuicultor'


class UserModel(Base):
    __tablename__ = "user"
    id = Column(Integer, primary_key=True, index=True)
    full_name = Column(String(255), nullable=False)
    email = Column(String(255), unique=True, index=True, nullable=False)
    password_hash = Column(String(255), nullable=False)
    role = Column(SAEnum(UserRole, name='user_roles'), nullable=False)
    supervisor_id = Column(Integer, ForeignKey("user.id"), nullable=True)
    created_at = Column(DateTime, server_default=func.now(), nullable=False)

    __table_args__ = (
        Index('idx_user_supervisor', 'supervisor_id'),
        Index('idx_user_role', 'role'),
    )

    supervisor = relationship("UserModel", remote_side=[id])
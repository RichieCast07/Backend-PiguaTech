from sqlalchemy import Column, Integer, String, DateTime, ForeignKey, Index
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from src.core.db.connection import Base


class ReportModel(Base):
    __tablename__ = "report"
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("user.id"), nullable=False)
    title = Column(String(255), nullable=False)
    file_url = Column(String(255), nullable=True)
    created_at = Column(DateTime, server_default=func.now(), nullable=False)

    user = relationship("UserModel")

    __table_args__ = (
        Index('idx_report_user', 'user_id'),
        Index('idx_report_created_at', 'created_at'),
    )

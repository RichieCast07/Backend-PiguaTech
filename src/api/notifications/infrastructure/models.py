from sqlalchemy import Column, Integer, DateTime, Text, Enum as SAEnum, Boolean, ForeignKey, Index
from sqlalchemy.sql import func, text
from src.core.db.connection import Base
import enum


class NotificationType(enum.Enum):
    alert = "alert"
    info = "info"


class NotificationModel(Base):
    __tablename__ = "notification"
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey('user.id'), nullable=False)
    pond_id = Column(Integer, ForeignKey('pond.id'), nullable=False)
    message = Column(Text, nullable=False)
    type = Column(SAEnum(NotificationType, name='notification_types'), nullable=False)
    is_read = Column(Boolean, server_default=text('0'), nullable=False)
    created_at = Column(DateTime, server_default=func.now(), nullable=False)

    __table_args__ = (
        Index('idx_notification_user', 'user_id'),
        Index('idx_notification_pond', 'pond_id'),
        Index('idx_notification_is_read', 'is_read'),
        Index('idx_notification_user_is_read', 'user_id', 'is_read'),
        Index('idx_notification_type', 'type'),
    )

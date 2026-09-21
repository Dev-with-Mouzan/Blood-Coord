# Chat/message model, linked by public_id (no phone exposed)

from datetime import datetime, timezone

from sqlalchemy import Boolean, CheckConstraint, Column, DateTime, ForeignKey, Integer, String, Text, UniqueConstraint
from sqlalchemy.orm import relationship

from app.core.database import Base
from app.core.utils import uuid_column


class ChatThread(Base):
    __tablename__ = "chat_threads"
    __table_args__ = (
        UniqueConstraint("donor_id", "requester_id", "blood_request_id", name="uq_thread_participants"),
    )

    id = Column(Integer, primary_key=True, index=True)
    public_id = uuid_column()

    donor_id = Column(Integer, ForeignKey("donors.id"), nullable=False, index=True)
    requester_id = Column(Integer, ForeignKey("requesters.id"), nullable=False, index=True)
    blood_request_id = Column(Integer, ForeignKey("blood_requests.id"), nullable=False, index=True)

    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))

    messages = relationship("Message", back_populates="thread", order_by="Message.created_at", cascade="all, delete-orphan")


class Message(Base):
    __tablename__ = "messages"
    __table_args__ = (
        CheckConstraint("sender_role IN ('donor', 'requester', 'system')", name="ck_message_sender_role"),
    )

    id = Column(Integer, primary_key=True, index=True)
    thread_id = Column(Integer, ForeignKey("chat_threads.id"), nullable=False, index=True)
    sender_id = Column(Integer, nullable=True)  # donor.id or requester.id; NULL for system messages

    sender_role = Column(String, nullable=False)  # "donor", "requester", or "system"
    content = Column(Text, nullable=False)
    is_read = Column(Boolean, default=False, nullable=False, index=True)
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc), index=True)

    thread = relationship("ChatThread", back_populates="messages")

from datetime import datetime, timezone

from sqlalchemy import Boolean, CheckConstraint, Column, DateTime, ForeignKey, Integer, String, Text
from sqlalchemy.orm import backref, relationship

from app.core.database import Base


class Notification(Base):
    __tablename__ = "notifications"
    __table_args__ = (
        CheckConstraint(
            "donor_id IS NOT NULL OR requester_id IS NOT NULL",
            name="ck_notification_has_recipient",
        ),
    )

    id = Column(Integer, primary_key=True, index=True)
    donor_id = Column(Integer, ForeignKey("donors.id"), nullable=True, index=True)
    requester_id = Column(Integer, ForeignKey("requesters.id"), nullable=True, index=True)
    title = Column(String(200), nullable=False)
    message = Column(Text, nullable=False)
    type = Column(String(50), nullable=False, default="request")
    blood_request_id = Column(Integer, ForeignKey("blood_requests.id"), nullable=True, index=True)
    is_read = Column(Boolean, default=False, nullable=False)
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc), nullable=False, index=True)

    donor = relationship("Donor", backref=backref("notifications", cascade="all, delete-orphan"))
    requester = relationship("Requester", backref=backref("notifications", cascade="all, delete-orphan"))

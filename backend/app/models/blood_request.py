from datetime import datetime, timezone

from sqlalchemy import CheckConstraint, Column, DateTime, ForeignKey, Integer, String
from sqlalchemy.orm import relationship

from app.core.database import Base
from app.core.utils import uuid_column


class BloodRequest(Base):
    __tablename__ = "blood_requests"
    __table_args__ = (
        CheckConstraint("status IN ('PENDING', 'FULFILLED', 'CLOSED')", name="ck_blood_request_status"),
        CheckConstraint("urgency IN ('CRITICAL', 'URGENT', 'NORMAL')", name="ck_blood_request_urgency"),
    )

    id = Column(Integer, primary_key=True, index=True)
    public_id = uuid_column()

    requester_id = Column(Integer, ForeignKey("requesters.id"), nullable=False, index=True)

    blood_type = Column(String, nullable=False, index=True)
    address = Column(String, nullable=False)
    hospital = Column(String, nullable=False)
    units_needed = Column(Integer, nullable=False, default=1)
    urgency = Column(String, nullable=False, default="NORMAL")
    patient_context = Column(String, nullable=True)
    status = Column(String, nullable=False, default="PENDING", index=True)

    created_at = Column(DateTime, nullable=False, default=lambda: datetime.now(timezone.utc), index=True)
    updated_at = Column(
        DateTime,
        nullable=False,
        default=lambda: datetime.now(timezone.utc),
        onupdate=lambda: datetime.now(timezone.utc),
    )

    requester = relationship("Requester", back_populates="blood_requests")

    @property
    def requester_public_id(self) -> str:
        return str(self.requester.public_id) if self.requester else ""

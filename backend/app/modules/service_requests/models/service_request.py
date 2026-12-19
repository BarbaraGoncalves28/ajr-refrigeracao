import uuid
from datetime import datetime

from sqlalchemy import CheckConstraint, DateTime, ForeignKey, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database.base import Base
from app.database.mixins import TimestampMixin


class ServiceRequest(TimestampMixin, Base):
    __tablename__ = "service_requests"
    __table_args__ = (
        CheckConstraint(
            "status IN ('pending', 'in_review', 'converted', 'rejected')",
            name="valid_service_request_status",
        ),
    )

    id: Mapped[uuid.UUID] = mapped_column(primary_key=True, default=uuid.uuid4)
    customer_id: Mapped[uuid.UUID | None] = mapped_column(
        ForeignKey("customers.id", ondelete="SET NULL"),
        nullable=True,
        index=True,
    )
    service_catalog_id: Mapped[uuid.UUID | None] = mapped_column(
        ForeignKey("service_catalog.id", ondelete="SET NULL"),
        nullable=True,
        index=True,
    )

    contact_name: Mapped[str] = mapped_column(String(180), nullable=False)
    contact_phone: Mapped[str] = mapped_column(String(30), nullable=False)
    contact_email: Mapped[str | None] = mapped_column(String(255))
    service_address: Mapped[str] = mapped_column(Text, nullable=False)

    equipment_description: Mapped[str | None] = mapped_column(Text)
    problem_description: Mapped[str] = mapped_column(Text, nullable=False)
    preferred_date: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    status: Mapped[str] = mapped_column(String(30), default="pending", nullable=False)
    internal_notes: Mapped[str | None] = mapped_column(Text)

    customer: Mapped["Customer | None"] = relationship()
    service: Mapped["ServiceCatalog | None"] = relationship()
    attachments: Mapped[list["RequestAttachment"]] = relationship(
        back_populates="service_request",
        cascade="all, delete-orphan",
    )
    quotes: Mapped[list["Quote"]] = relationship(back_populates="service_request")

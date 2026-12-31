
import uuid
from datetime import date, datetime, timezone

from sqlalchemy import (
    Boolean,
    Date,
    DateTime,
    ForeignKey,
    Integer,
    String,
    UniqueConstraint
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import Base


class DocumentVersion(Base):
    __tablename__ = "document_versions"

    __table_args__ = (
        UniqueConstraint(
            "document_id",
            "version_number",
            name="uq_document_version"
        ),
    )

    id: Mapped[uuid.UUID] = mapped_column(
        primary_key=True,
        default=uuid.uuid4
    )

    document_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("policy_documents.id", ondelete="CASCADE"),
        nullable=False,
        index=True
    )

    version_number: Mapped[int] = mapped_column(
        Integer,
        nullable=False
    )

    publication_date: Mapped[date | None] = mapped_column(
        Date,
        nullable=True
    )

    effective_from: Mapped[date | None] = mapped_column(
        Date,
        nullable=True
    )

    effective_to: Mapped[date | None] = mapped_column(
        Date,
        nullable=True
    )

    file_path: Mapped[str] = mapped_column(
        String(1000),
        nullable=False
    )

    file_hash: Mapped[str | None] = mapped_column(
        String(64),
        nullable=True
    )

    page_count: Mapped[int | None] = mapped_column(
        Integer,
        nullable=True
    )

    status: Mapped[str] = mapped_column(
        String(30),
        default="active",
        nullable=False
    )

    is_current: Mapped[bool] = mapped_column(
        Boolean,
        default=True,
        nullable=False
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        nullable=False
    )

    document: Mapped["PolicyDocument"] = relationship(
        back_populates="versions"
    )


from sqlalchemy import Column, ForeignKey, Table, Uuid

from app.models.base import Base


document_products = Table(
    "document_products",
    Base.metadata,

    Column(
        "document_id",
        Uuid(as_uuid=True),
        ForeignKey("policy_documents.id", ondelete="CASCADE"),
        primary_key=True
    ),

    Column(
        "product_id",
        Uuid(as_uuid=True),
        ForeignKey("products.id", ondelete="CASCADE"),
        primary_key=True
    )
)

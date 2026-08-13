from sqlalchemy import Float, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column

from .base import Base, TimestampMixin, uuid_pk


class StoragePool(Base, TimestampMixin):
    __tablename__ = "storage_pools"

    id: Mapped[str] = uuid_pk()
    name: Mapped[str] = mapped_column(String(255), unique=True, nullable=False)
    driver: Mapped[str] = mapped_column(String(50), nullable=False)
    source: Mapped[str | None] = mapped_column(String(512))
    total_bytes: Mapped[int | None] = mapped_column(Integer)
    used_bytes: Mapped[int | None] = mapped_column(Integer)
    config_json: Mapped[str] = mapped_column(Text, default="{}")


class Volume(Base, TimestampMixin):
    __tablename__ = "volumes"

    id: Mapped[str] = uuid_pk()
    name: Mapped[str] = mapped_column(String(255), nullable=False)
    pool_id: Mapped[str] = mapped_column(String(36), nullable=False)
    size_bytes: Mapped[int | None] = mapped_column(Integer)
    type: Mapped[str] = mapped_column(String(50), default="filesystem")


class Network(Base, TimestampMixin):
    __tablename__ = "networks"

    id: Mapped[str] = uuid_pk()
    name: Mapped[str] = mapped_column(String(255), unique=True, nullable=False)
    bridge: Mapped[str | None] = mapped_column(String(50))
    subnet_cidr: Mapped[str | None] = mapped_column(String(45))
    acl_rules_json: Mapped[str] = mapped_column(Text, default="[]")
    managed: Mapped[bool] = mapped_column(default=False)


class Product(Base, TimestampMixin):
    __tablename__ = "products"

    id: Mapped[str] = uuid_pk()
    name: Mapped[str] = mapped_column(String(255), nullable=False)
    sku: Mapped[str] = mapped_column(String(100), unique=True, nullable=False)
    price_cents: Mapped[int] = mapped_column(Integer, default=0)
    category: Mapped[str | None] = mapped_column(String(100))


class Transaction(Base, TimestampMixin):
    __tablename__ = "transactions"

    id: Mapped[str] = uuid_pk()
    customer_id: Mapped[str | None] = mapped_column(String(36))
    agent_id: Mapped[str | None] = mapped_column(String(36))
    items_json: Mapped[str] = mapped_column(Text, default="[]")
    total_cents: Mapped[int] = mapped_column(Integer, default=0)
    payment_method: Mapped[str | None] = mapped_column(String(50))

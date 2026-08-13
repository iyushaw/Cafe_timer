from sqlalchemy import String, Text
from sqlalchemy.orm import Mapped, mapped_column

from .base import Base, TimestampMixin, uuid_pk


class Customer(Base, TimestampMixin):
    __tablename__ = "customers"

    id: Mapped[str] = uuid_pk()
    username: Mapped[str] = mapped_column(String(255), unique=True, nullable=False)
    display_name: Mapped[str | None] = mapped_column(String(255))
    email: Mapped[str | None] = mapped_column(String(255))
    oidc_provider: Mapped[str | None] = mapped_column(String(100))
    oidc_sub: Mapped[str | None] = mapped_column(String(255))
    organization_id: Mapped[str | None] = mapped_column(String(36))


class ClientCertificate(Base, TimestampMixin):
    __tablename__ = "client_certificates"

    id: Mapped[str] = uuid_pk()
    serial_number: Mapped[str] = mapped_column(String(255), unique=True, nullable=False)
    common_name: Mapped[str] = mapped_column(String(255), nullable=False)
    public_key_pem: Mapped[str] = mapped_column(Text, nullable=False)
    expires_at: Mapped[str] = mapped_column(String(50), nullable=False)
    revoked: Mapped[bool] = mapped_column(default=False)
    customer_id: Mapped[str | None] = mapped_column(String(36))


class Organization(Base, TimestampMixin):
    __tablename__ = "organizations"

    id: Mapped[str] = uuid_pk()
    name: Mapped[str] = mapped_column(String(255), unique=True, nullable=False)
    parent_id: Mapped[str | None] = mapped_column(String(36))
    project_config_json: Mapped[str] = mapped_column(Text, default="{}")

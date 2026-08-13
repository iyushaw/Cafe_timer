from sqlalchemy import Float, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from .base import Base, TimestampMixin, uuid_pk


class Agent(Base, TimestampMixin):
    __tablename__ = "agents"

    id: Mapped[str] = uuid_pk()
    hostname: Mapped[str] = mapped_column(String(255), unique=True, nullable=False)
    cpu_percent: Mapped[float] = mapped_column(Float, default=0.0)
    ram_percent: Mapped[float] = mapped_column(Float, default=0.0)
    active_user: Mapped[str | None] = mapped_column(String(255), nullable=True)
    connection_state: Mapped[str] = mapped_column(
        String(50), default="disconnected"
    )
    last_seen: Mapped[str | None] = mapped_column(String(50), nullable=True)
    ip_address: Mapped[str | None] = mapped_column(String(45), nullable=True)
    organization_id: Mapped[str | None] = mapped_column(String(36), nullable=True)
    profile_id: Mapped[str | None] = mapped_column(String(36), nullable=True)


class InterrogationMetadata(Base, TimestampMixin):
    __tablename__ = "interrogation_metadata"

    id: Mapped[str] = uuid_pk()
    agent_id: Mapped[str] = mapped_column(String(36), nullable=False, index=True)
    os_version: Mapped[str | None] = mapped_column(String(255))
    kernel_version: Mapped[str | None] = mapped_column(String(255))
    cpu_model: Mapped[str | None] = mapped_column(String(255))
    total_ram_mb: Mapped[int | None] = mapped_column(Integer)
    disk_info: Mapped[str | None] = mapped_column(Text)
    network_interfaces: Mapped[str | None] = mapped_column(Text)
    installed_software: Mapped[str | None] = mapped_column(Text)


class Label(Base, TimestampMixin):
    __tablename__ = "labels"

    id: Mapped[str] = uuid_pk()
    name: Mapped[str] = mapped_column(String(255), unique=True, nullable=False)
    color: Mapped[str | None] = mapped_column(String(7))
    description: Mapped[str | None] = mapped_column(Text)


class Profile(Base, TimestampMixin):
    __tablename__ = "profiles"

    id: Mapped[str] = uuid_pk()
    name: Mapped[str] = mapped_column(String(255), unique=True, nullable=False)
    config_json: Mapped[str] = mapped_column(Text, default="{}")
    resource_limits_json: Mapped[str] = mapped_column(Text, default="{}")

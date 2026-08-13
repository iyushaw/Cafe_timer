from sqlalchemy import Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column

from .base import Base, TimestampMixin, uuid_pk


class Artifact(Base, TimestampMixin):
    __tablename__ = "artifacts"

    id: Mapped[str] = uuid_pk()
    name: Mapped[str] = mapped_column(String(255), unique=True, nullable=False)
    description: Mapped[str | None] = mapped_column(Text)
    vql_script: Mapped[str] = mapped_column(Text, nullable=False)
    parameters_json: Mapped[str] = mapped_column(Text, default="[]")
    source_url: Mapped[str | None] = mapped_column(String(512))


class Hunt(Base, TimestampMixin):
    __tablename__ = "hunts"

    id: Mapped[str] = uuid_pk()
    name: Mapped[str] = mapped_column(String(255), nullable=False)
    artifact_id: Mapped[str] = mapped_column(String(36), nullable=False)
    target_labels_json: Mapped[str] = mapped_column(Text, default="[]")
    target_agent_ids_json: Mapped[str] = mapped_column(Text, default="[]")
    status: Mapped[str] = mapped_column(String(50), default="pending")
    started_at: Mapped[str | None] = mapped_column(String(50))
    completed_at: Mapped[str | None] = mapped_column(String(50))
    result_summary: Mapped[str | None] = mapped_column(Text)


class CommandHistory(Base, TimestampMixin):
    __tablename__ = "command_history"

    id: Mapped[str] = uuid_pk()
    command_id: Mapped[str] = mapped_column(String(36), unique=True, nullable=False)
    agent_id: Mapped[str] = mapped_column(String(36), nullable=False, index=True)
    action: Mapped[str] = mapped_column(String(50), nullable=False)
    payload_hash: Mapped[str] = mapped_column(String(64), nullable=False)
    signature: Mapped[str] = mapped_column(Text, nullable=False)
    signer_cert: Mapped[str] = mapped_column(Text, nullable=False)
    issued_by: Mapped[str] = mapped_column(String(255), nullable=False)
    acked: Mapped[bool] = mapped_column(default=False)
    executed_at: Mapped[str | None] = mapped_column(String(50))

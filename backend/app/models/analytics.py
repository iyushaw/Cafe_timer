from sqlalchemy import Float, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column

from .base import Base, TimestampMixin, uuid_pk


class DetailedReport(Base, TimestampMixin):
    __tablename__ = "detailed_reports"

    id: Mapped[str] = uuid_pk()
    report_type: Mapped[str] = mapped_column(String(100), nullable=False)
    period_start: Mapped[str] = mapped_column(String(50), nullable=False)
    period_end: Mapped[str] = mapped_column(String(50), nullable=False)
    data_json: Mapped[str] = mapped_column(Text, default="{}")
    generated_by: Mapped[str | None] = mapped_column(String(255))


class EventLog(Base, TimestampMixin):
    __tablename__ = "event_logs"

    id: Mapped[str] = uuid_pk()
    agent_id: Mapped[str] = mapped_column(String(36), nullable=False, index=True)
    event_type: Mapped[str] = mapped_column(String(100), nullable=False)
    severity: Mapped[str] = mapped_column(String(20), default="info")
    description: Mapped[str | None] = mapped_column(Text)
    raw_data: Mapped[str | None] = mapped_column(Text)


class Metric(Base, TimestampMixin):
    __tablename__ = "metrics"

    id: Mapped[str] = uuid_pk()
    agent_id: Mapped[str] = mapped_column(String(36), nullable=False, index=True)
    metric_name: Mapped[str] = mapped_column(String(255), nullable=False)
    metric_value: Mapped[float] = mapped_column(Float, nullable=False)
    unit: Mapped[str | None] = mapped_column(String(50))
    recorded_at: Mapped[str] = mapped_column(String(50), nullable=False)

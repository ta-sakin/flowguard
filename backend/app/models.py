import uuid
from datetime import datetime, timezone
from sqlalchemy import DateTime, Float, Integer, JSON, String, Text
from sqlalchemy.orm import Mapped, mapped_column
from app.db import Base


class WorkflowRun(Base):
    __tablename__ = "workflow_runs"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    tenant_id: Mapped[str] = mapped_column(String(64), index=True, default="default-tenant")
    workflow_type: Mapped[str] = mapped_column(String(64), default="company_due_diligence")
    status: Mapped[str] = mapped_column(
        String(32), index=True, default="QUEUED"
    )  # QUEUED | RUNNING | AWAITING_APPROVAL | COMPLETED | FAILED
    current_step: Mapped[str] = mapped_column(String(64), default="init")
    input_payload: Mapped[dict] = mapped_column(JSON, default=dict)
    checkpoints: Mapped[dict] = mapped_column(JSON, default=dict)
    final_output: Mapped[dict | None] = mapped_column(JSON, nullable=True)
    confidence_score: Mapped[float | None] = mapped_column(Float, nullable=True)
    total_tokens: Mapped[int] = mapped_column(Integer, default=0)
    estimated_cost_usd: Mapped[float] = mapped_column(Float, default=0.0)
    latency_ms: Mapped[int] = mapped_column(Integer, default=0)
    error_message: Mapped[str | None] = mapped_column(Text, nullable=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=lambda: datetime.now(timezone.utc)
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        onupdate=lambda: datetime.now(timezone.utc),
    )

import asyncio
import json
from contextlib import asynccontextmanager
import redis.asyncio as aioredis
from arq import create_pool
from arq.connections import RedisSettings
from fastapi import Depends, FastAPI, Header, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse
from sqlalchemy import desc, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.config import settings
from app.db import Base, engine, get_db
from app.models import WorkflowRun
from app.schemas import ApprovalDecisionRequest, WorkflowCreateRequest


@asynccontextmanager
async def lifespan(app: FastAPI):
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    app.state.arq_pool = await create_pool(RedisSettings.from_dsn(settings.redis_url))
    yield
    await app.state.arq_pool.close()


app = FastAPI(title="FlowGuard Agentic Workflow Engine", version="0.1.0", lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/health")
async def health():
    return {"status": "ok"}


@app.post("/api/workflows", status_code=201)
async def create_workflow(
    payload: WorkflowCreateRequest,
    x_tenant_id: str | None = Header(default=None),
    db: AsyncSession = Depends(get_db),
):
    tenant = x_tenant_id or payload.tenant_id
    run = WorkflowRun(
        tenant_id=tenant,
        workflow_type=payload.workflow_type,
        input_payload=payload.model_dump(),
    )
    db.add(run)
    await db.commit()
    await db.refresh(run)

    await app.state.arq_pool.enqueue_job("run_workflow_job", run.id)
    return run


@app.get("/api/workflows")
async def list_workflows(
    x_tenant_id: str = Header(default="default-tenant"),
    db: AsyncSession = Depends(get_db),
):
    stmt = (
        select(WorkflowRun)
        .where(WorkflowRun.tenant_id == x_tenant_id)
        .order_by(desc(WorkflowRun.created_at))
        .limit(50)
    )
    result = await db.execute(stmt)
    return result.scalars().all()


@app.post("/api/workflows/{run_id}/approve")
async def resolve_approval(
    run_id: str,
    decision: ApprovalDecisionRequest,
    db: AsyncSession = Depends(get_db),
):
    result = await db.execute(select(WorkflowRun).where(WorkflowRun.id == run_id))
    run = result.scalar_one_or_none()
    if not run:
        raise HTTPException(status_code=404, detail="Workflow run not found")
    if run.status != "AWAITING_APPROVAL":
        raise HTTPException(status_code=400, detail="Workflow is not awaiting approval")

    run.status = "COMPLETED" if decision.approved else "FAILED"
    run.current_step = "human_approved" if decision.approved else "human_rejected"
    if decision.reviewer_note:
        run.checkpoints = {**run.checkpoints, "reviewer_note": decision.reviewer_note}
    await db.commit()
    await db.refresh(run)
    return run


@app.get("/api/workflows/{run_id}/stream")
async def stream_workflow(run_id: str):
    async def event_generator():
        redis_client = aioredis.from_url(settings.redis_url, decode_responses=True)
        pubsub = redis_client.pubsub()
        await pubsub.subscribe(f"run:{run_id}")
        try:
            yield f"data: {json.dumps({'run_id': run_id, 'event': 'connected'})}\n\n"
            async for message in pubsub.listen():
                if message["type"] == "message":
                    yield f"data: {json.dumps({'run_id': run_id, 'state': message['data']})}\n\n"
                    if message["data"].startswith(("COMPLETED", "FAILED", "AWAITING_APPROVAL")):
                        break
                await asyncio.sleep(0.05)
        finally:
            await pubsub.unsubscribe(f"run:{run_id}")
            await redis_client.close()

    return StreamingResponse(event_generator(), media_type="text/event-stream")

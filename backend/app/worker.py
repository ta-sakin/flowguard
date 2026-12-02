import time
import redis.asyncio as aioredis
from arq.connections import RedisSettings
from sqlalchemy import select
from app.agent import execute_enrichment_step
from app.config import settings
from app.db import AsyncSessionLocal
from app.models import WorkflowRun


async def publish_event(redis_client, run_id: str, status: str, step: str):
    await redis_client.publish(f"run:{run_id}", f"{status}:{step}")


async def run_workflow_job(ctx, run_id: str):
    start_time = time.perf_counter()
    redis_client = ctx["redis"]

    async with AsyncSessionLocal() as db:
        result = await db.execute(select(WorkflowRun).where(WorkflowRun.id == run_id))
        run = result.scalar_one_or_none()
        if not run:
            return

        try:
            run.status = "RUNNING"
            run.current_step = "mcp_enrichment"
            await db.commit()
            await publish_event(redis_client, run_id, run.status, run.current_step)

            # Resume from checkpoint if step already succeeded on prior attempt
            if "enrichment" not in run.checkpoints:
                dossier, usage = await execute_enrichment_step(
                    company_name=run.input_payload["company_name"],
                    domain=run.input_payload["domain"],
                )
                run.checkpoints = {
                    **run.checkpoints,
                    "enrichment": dossier.model_dump(),
                }
                run.total_tokens += usage["tokens"]
                run.estimated_cost_usd += usage["cost_usd"]
                await db.commit()

            enrichment_data = run.checkpoints["enrichment"]
            confidence = enrichment_data["confidence_score"]
            run.confidence_score = confidence
            run.final_output = enrichment_data
            run.latency_ms = int((time.perf_counter() - start_time) * 1000)

            if confidence < settings.hitl_confidence_threshold:
                run.status = "AWAITING_APPROVAL"
                run.current_step = "human_review_gate"
            else:
                run.status = "COMPLETED"
                run.current_step = "done"

            await db.commit()
            await publish_event(redis_client, run_id, run.status, run.current_step)

        except Exception as exc:
            run.status = "FAILED"
            run.error_message = str(exc)
            run.latency_ms = int((time.perf_counter() - start_time) * 1000)
            await db.commit()
            await publish_event(redis_client, run_id, run.status, "error")
            raise


class WorkerSettings:
    functions = [run_workflow_job]
    redis_settings = RedisSettings.from_dsn(settings.redis_url)
    max_tries = 3
    retry_jobs = True

import time
import logging
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from prometheus_client import Counter, Histogram, generate_latest, CONTENT_TYPE_LATEST
from starlette.responses import Response
from app.core.config import settings
from app.core.schemas import ChatRequest, ChatResponse
from app.core.guardrails import validate_question
from app.agents.workflow import run_workflow, cache_key
from app.services.cache import get_cache, set_cache

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
log = logging.getLogger("talentops")
REQUESTS = Counter("talentops_chat_requests_total", "Chat requests", ["status"])
LATENCY = Histogram("talentops_chat_latency_seconds", "Chat request latency")
app = FastAPI(title="TalentOps AI", version="0.1.0", description="Enterprise recruitment agent platform starter")
app.add_middleware(CORSMiddleware, allow_origins=[x.strip() for x in settings.cors_origins.split(",")], allow_credentials=True, allow_methods=["*"], allow_headers=["*"])

@app.get("/health")
async def health():
    return {"status": "ok", "environment": settings.app_env, "demo_mode": settings.demo_mode}

@app.get("/metrics")
async def metrics():
    return Response(generate_latest(), media_type=CONTENT_TYPE_LATEST)

@app.post("/api/v1/chat", response_model=ChatResponse)
async def chat(payload: ChatRequest):
    started = time.perf_counter()
    question = validate_question(payload.question)
    key = cache_key(question)
    try:
        cached = await get_cache(key)
        if cached:
            cached["cached"] = True
            REQUESTS.labels(status="cache_hit").inc()
            return cached
        result = await run_workflow(question)
        data = result.model_dump()
        await set_cache(key, data)
        REQUESTS.labels(status="success").inc()
        log.info("chat_completed intent=%s duration_ms=%.1f", result.intent, (time.perf_counter()-started)*1000)
        return result
    except Exception as exc:
        REQUESTS.labels(status="error").inc()
        log.exception("chat_failed")
        raise HTTPException(status_code=500, detail="The assistant could not complete this request. Check server logs.") from exc
    finally:
        LATENCY.observe(time.perf_counter() - started)

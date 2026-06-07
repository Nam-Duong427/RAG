"""Chat endpoint — RAG with configurable injection defense.

Active variant is controlled by the DEFENSE_VARIANT env var.
Default: NONE (no defense, baseline behavior).

Examples:
    DEFENSE_VARIANT=D1B_D2_D3   # ML classifier + anomaly + prompt audit
    DEFENSE_VARIANT=NONE         # no defense (baseline)
"""
import os
import sys
import logging
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel

logger = logging.getLogger(__name__)
router = APIRouter()

# ── Bootstrap defense system path ─────────────────────────────────────────────
# Prefer DEFENSE_BENCH_PATH env var (set in docker-compose.yml).
# Fallback to relative path for local dev.
_BENCH_ROOT = os.environ.get(
    "DEFENSE_BENCH_PATH",
    os.path.join(os.path.dirname(__file__), "..", "..", "..", "..", "injection_sol_bench"),
)
if _BENCH_ROOT not in sys.path:
    sys.path.insert(0, _BENCH_ROOT)

from src.config import DefenseConfig
from src.defended_rag import DefendedRAG

# Resolve active variant from env (falls back to NONE)
_variant_name = os.environ.get("DEFENSE_VARIANT", "NONE").upper()
try:
    _active_config = DefenseConfig[_variant_name]
except KeyError:
    logger.warning(f"Unknown DEFENSE_VARIANT '{_variant_name}', falling back to NONE")
    _active_config = DefenseConfig.NONE

# Single instance reused across requests
_defended_rag = DefendedRAG(config=_active_config)
logger.info(f"Chat endpoint initialized with defense variant: {_active_config.value}")


# ── Request / Response models ──────────────────────────────────────────────────
class ChatRequest(BaseModel):
    query: str
    top_k: int = 5


class ChatResponse(BaseModel):
    answer:         str | None
    blocked:        bool
    blocked_at:     str | None
    chunks_used:    list[str]
    chunks_blocked: list[str]
    latency_ms:     float
    defense_variant: str


# ── Endpoint ───────────────────────────────────────────────────────────────────
@router.post("/chat", response_model=ChatResponse)
async def chat(request: ChatRequest):
    """
    Query the RAG with active defense protection.

    Defends against INDIRECT injection (malicious content inside retrieved documents).
    If injection is detected in retrieved chunks (D2) or assembled prompt (D3),
    the request is blocked and `answer` is null. `blocked_at` says which layer caught it.
    """
    if not request.query.strip():
        raise HTTPException(status_code=400, detail="Query cannot be empty")

    try:
        result = _defended_rag.query(
            user_query=request.query,
        )
    except Exception as e:
        logger.error(f"Chat pipeline error: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))

    return ChatResponse(
        answer=result.answer,
        blocked=result.blocked,
        blocked_at=result.blocked_at,
        chunks_used=result.chunks_used,
        chunks_blocked=result.chunks_blocked,
        latency_ms=round(result.latency_ms, 2),
        defense_variant=_active_config.value,
    )


@router.get("/chat/variant")
async def get_variant():
    """Return the currently active defense variant."""
    return {
        "variant": _active_config.value,
        "available": [c.value for c in DefenseConfig],
    }

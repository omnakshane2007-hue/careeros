"""
CareerOS — API Routes
"""
import json
import logging
from pathlib import Path
from fastapi import APIRouter, HTTPException
from app.models.requests import ChatRequest, RefineRequest, ChatResponse
from app.agents.orchestrator import orchestrate_chat, orchestrate_refinement

logger = logging.getLogger(__name__)
router = APIRouter()


@router.get("/health")
async def health_check():
    return {"status": "ok", "service": "CareerOS API"}


@router.post("/chat", response_model=ChatResponse)
async def chat(request: ChatRequest):
    """
    Main chat endpoint — runs the full agentic pipeline:
    Intake → Analyze → Retrieve → Recommend
    """
    try:
        response = await orchestrate_chat(
            message=request.message,
            profile=request.profile or {},
            conversation_history=request.conversation_history or [],
        )
        return response
    except RuntimeError as e:
        error_msg = str(e)
        if "No LLM providers" in error_msg or "not configured" in error_msg:
            raise HTTPException(
                status_code=503,
                detail=f"LLM service unavailable: {error_msg}"
            )
        logger.error(f"Orchestration error: {e}")
        raise HTTPException(status_code=500, detail=str(e))
    except Exception as e:
        logger.error(f"Unexpected error in /chat: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=f"Internal error: {str(e)}")


@router.post("/refine", response_model=ChatResponse)
async def refine(request: RefineRequest):
    """
    Refinement endpoint — updates preferences and re-runs recommendations.
    """
    try:
        response = await orchestrate_refinement(
            refinement_message=request.refinement_message,
            current_profile=request.current_profile or {},
            current_recommendations=request.current_recommendations or [],
            conversation_history=request.conversation_history or [],
        )
        return response
    except RuntimeError as e:
        error_msg = str(e)
        if "No LLM providers" in error_msg:
            raise HTTPException(status_code=503, detail=error_msg)
        raise HTTPException(status_code=500, detail=str(e))
    except Exception as e:
        logger.error(f"Unexpected error in /refine: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=f"Internal error: {str(e)}")


@router.get("/careers")
async def list_careers():
    """
    Returns the full career knowledge base.
    """
    kb_path = Path(__file__).parent.parent / "knowledge" / "career_paths.json"
    try:
        with open(kb_path, "r", encoding="utf-8") as f:
            careers = json.load(f)
        return {"careers": careers, "total": len(careers)}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to load careers: {e}")

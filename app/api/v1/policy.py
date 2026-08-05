"""
Policy Vector Retrieval Search Endpoint Controller.
"""

from fastapi import APIRouter
from app.schemas.policy import PolicySearchRequest, PolicySearchResponse, PolicySearchResultItem
from app.services.policy_service import policy_service

router = APIRouter(prefix="/policy", tags=["Policy Search (RAG)"])


@router.post("/search", response_model=PolicySearchResponse)
async def search_policy(payload: PolicySearchRequest) -> PolicySearchResponse:
    """
    Search policy vector database for matching policy context chunks.
    Pure retrieval test endpoint (no LLM generation).
    """
    try:
        results = policy_service.retrieve_policy_context(
            question=payload.query,
            top_k=payload.top_k or 3,
        )
        items = [PolicySearchResultItem(text=r["text"], source=r["source"]) for r in results]
        return PolicySearchResponse(results=items)
    except Exception:
        return PolicySearchResponse(results=[])

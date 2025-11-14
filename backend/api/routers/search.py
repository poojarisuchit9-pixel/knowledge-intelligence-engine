"""
Search Router
Handles semantic search queries
"""

import logging
from typing import Optional, List
from pydantic import BaseModel

from fastapi import APIRouter, HTTPException, Query

logger = logging.getLogger(__name__)

router = APIRouter()


class SearchResult(BaseModel):
    """Search result model"""
    rank: int
    score: float
    text: str
    metadata: dict


class SearchResponse(BaseModel):
    """Search response model"""
    query: str
    results: List[SearchResult]
    num_results: int


class SummaryRequest(BaseModel):
    """Summary request model"""
    query: str
    max_length: Optional[int] = 150


class SummaryResponse(BaseModel):
    """Summary response model"""
    query: str
    summary: str
    num_sources: int
    sources: Optional[List[dict]] = None


@router.get("/search", response_model=SearchResponse)
async def search_documents(
    q: str = Query(..., description="Search query"),
    top_k: int = Query(5, description="Number of results to return", ge=1, le=20)
):
    """
    Perform semantic search over documents

    Args:
        q: Search query
        top_k: Number of results to return

    Returns:
        Search results
    """
    try:
        from ..main import get_app_state
        app_state = get_app_state()

        if not q or not q.strip():
            raise HTTPException(status_code=400, detail="Query cannot be empty")

        # Get retriever
        retriever = app_state['retriever']

        # Perform search
        results = retriever.retrieve(q, top_k=top_k)

        # Format results
        search_results = []
        for result in results:
            search_results.append(SearchResult(
                rank=result['rank'],
                score=result['score'],
                text=result.get('text', result['metadata'].get('text', '')),
                metadata=result['metadata']
            ))

        return SearchResponse(
            query=q,
            results=search_results,
            num_results=len(search_results)
        )

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error in search endpoint: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/summarize", response_model=SummaryResponse)
async def summarize_search(
    request: SummaryRequest
):
    """
    Search and summarize relevant documents

    Args:
        request: Summary request with query and max_length

    Returns:
        Summary of relevant documents
    """
    try:
        from ..main import get_app_state
        app_state = get_app_state()

        if not request.query or not request.query.strip():
            raise HTTPException(status_code=400, detail="Query cannot be empty")

        # Get components
        retriever = app_state['retriever']
        summarizer = app_state['summarizer']

        # Retrieve documents
        retrieval_result = retriever.retrieve_with_context(
            request.query,
            top_k=5,
            include_metadata=True
        )

        if retrieval_result['num_sources'] == 0:
            return SummaryResponse(
                query=request.query,
                summary="No relevant documents found.",
                num_sources=0,
                sources=[]
            )

        # Summarize
        summary_result = summarizer.summarize_retrieved_documents(
            retrieval_result,
            max_length=request.max_length
        )

        return SummaryResponse(
            query=request.query,
            summary=summary_result['summary'],
            num_sources=summary_result['num_sources'],
            sources=summary_result.get('sources', [])
        )

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error in summarize endpoint: {e}")
        raise HTTPException(status_code=500, detail=str(e))

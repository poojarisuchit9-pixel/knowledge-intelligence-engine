"""
Chat Router
Handles question answering and conversational queries
"""

import logging
from typing import Optional, List
from pydantic import BaseModel

from fastapi import APIRouter, HTTPException

logger = logging.getLogger(__name__)

router = APIRouter()


class QueryRequest(BaseModel):
    """Query request model"""
    question: str
    top_k: Optional[int] = 5
    return_sources: Optional[bool] = True


class Source(BaseModel):
    """Source document model"""
    rank: int
    score: float
    text: str
    metadata: Optional[dict] = None


class QueryResponse(BaseModel):
    """Query response model"""
    question: str
    answer: str
    confidence: float
    num_sources: int
    sources: Optional[List[Source]] = None


class BatchQueryRequest(BaseModel):
    """Batch query request model"""
    questions: List[str]
    top_k: Optional[int] = 5
    return_sources: Optional[bool] = False


class BatchQueryResponse(BaseModel):
    """Batch query response model"""
    queries: List[QueryResponse]
    num_queries: int


@router.post("/query", response_model=QueryResponse)
async def answer_question(request: QueryRequest):
    """
    Answer a question using retrieved context

    Args:
        request: Query request with question and parameters

    Returns:
        Answer with confidence and sources
    """
    try:
        from ..main import get_app_state
        app_state = get_app_state()

        if not request.question or not request.question.strip():
            raise HTTPException(status_code=400, detail="Question cannot be empty")

        # Get QA chain
        qa_chain = app_state['qa_chain']

        # Answer question
        result = qa_chain.answer(
            request.question,
            top_k=request.top_k,
            return_sources=request.return_sources
        )

        if 'error' in result:
            raise HTTPException(status_code=500, detail=result['error'])

        # Format sources
        sources = None
        if request.return_sources and 'sources' in result:
            sources = [
                Source(
                    rank=src['rank'],
                    score=src['score'],
                    text=src['text'],
                    metadata=src.get('metadata')
                )
                for src in result['sources']
            ]

        return QueryResponse(
            question=result['question'],
            answer=result['answer'],
            confidence=result['confidence'],
            num_sources=result.get('num_sources', 0),
            sources=sources
        )

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error in query endpoint: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/query/batch", response_model=BatchQueryResponse)
async def answer_questions_batch(request: BatchQueryRequest):
    """
    Answer multiple questions

    Args:
        request: Batch query request

    Returns:
        List of answers
    """
    try:
        from ..main import get_app_state
        app_state = get_app_state()

        if not request.questions:
            raise HTTPException(status_code=400, detail="No questions provided")

        # Get QA chain
        qa_chain = app_state['qa_chain']

        # Answer all questions
        results = qa_chain.answer_batch(
            request.questions,
            top_k=request.top_k,
            return_sources=request.return_sources
        )

        # Format responses
        queries = []
        for result in results:
            sources = None
            if request.return_sources and 'sources' in result:
                sources = [
                    Source(
                        rank=src['rank'],
                        score=src['score'],
                        text=src['text'],
                        metadata=src.get('metadata')
                    )
                    for src in result['sources']
                ]

            queries.append(QueryResponse(
                question=result['question'],
                answer=result['answer'],
                confidence=result['confidence'],
                num_sources=result.get('num_sources', 0),
                sources=sources
            ))

        return BatchQueryResponse(
            queries=queries,
            num_queries=len(queries)
        )

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error in batch query endpoint: {e}")
        raise HTTPException(status_code=500, detail=str(e))

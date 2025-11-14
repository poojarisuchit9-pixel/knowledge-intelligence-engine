"""
Q&A Chain Module
Handles question answering over retrieved documents
"""

import logging
from typing import Dict, Any, Optional, List
from transformers import pipeline
import torch

logger = logging.getLogger(__name__)


class QAChain:
    """
    Question Answering chain using retrieved context
    """

    def __init__(
        self,
        retriever,
        model_name: str = "deepset/roberta-base-squad2",
        device: Optional[str] = None
    ):
        """
        Initialize the QA chain

        Args:
            retriever: Retriever instance
            model_name: Name of the QA model (from HuggingFace)
            device: Device to run on ('cuda', 'cpu', or None for auto-detect)
        """
        self.retriever = retriever

        # Auto-detect device
        if device is None:
            device = 0 if torch.cuda.is_available() else -1
        else:
            device = 0 if device == 'cuda' else -1

        self.device = device

        logger.info(f"Loading QA model: {model_name}")

        try:
            self.qa_pipeline = pipeline(
                "question-answering",
                model=model_name,
                device=device
            )
            logger.info("QA model loaded successfully")
        except Exception as e:
            logger.error(f"Error loading QA model: {e}")
            self.qa_pipeline = None

    def answer(
        self,
        question: str,
        top_k: int = 5,
        return_sources: bool = True
    ) -> Dict[str, Any]:
        """
        Answer a question using retrieved context

        Args:
            question: Question to answer
            top_k: Number of documents to retrieve
            return_sources: Whether to return source documents

        Returns:
            Dictionary with answer, confidence, and optional sources
        """
        try:
            if not question or not question.strip():
                return {
                    'question': question,
                    'answer': '',
                    'confidence': 0.0,
                    'error': 'Empty question provided'
                }

            # Retrieve relevant documents
            logger.info(f"Answering question: {question[:100]}...")
            retrieval_result = self.retriever.retrieve_with_context(
                question,
                top_k=top_k,
                include_metadata=return_sources
            )

            context = retrieval_result['context']

            if not context:
                return {
                    'question': question,
                    'answer': 'No relevant documents found to answer the question.',
                    'confidence': 0.0,
                    'sources': [] if return_sources else None,
                    'num_sources': 0
                }

            # Generate answer using QA model
            if self.qa_pipeline:
                try:
                    # Truncate context if too long (max ~4000 chars for most models)
                    max_context_length = 4000
                    if len(context) > max_context_length:
                        context = context[:max_context_length]
                        logger.warning(f"Truncated context to {max_context_length} characters")

                    result = self.qa_pipeline(
                        question=question,
                        context=context
                    )

                    answer = result['answer']
                    confidence = result['score']

                except Exception as e:
                    logger.error(f"Error running QA pipeline: {e}")
                    # Fallback: return first chunk of context
                    answer = self._extract_simple_answer(question, context)
                    confidence = 0.5
            else:
                # Fallback if model not loaded
                answer = self._extract_simple_answer(question, context)
                confidence = 0.5

            response = {
                'question': question,
                'answer': answer,
                'confidence': float(confidence),
                'num_sources': retrieval_result['num_sources']
            }

            if return_sources:
                response['sources'] = retrieval_result['sources']

            logger.info(f"Generated answer with confidence {confidence:.2f}")
            return response

        except Exception as e:
            logger.error(f"Error answering question: {e}")
            return {
                'question': question,
                'answer': '',
                'confidence': 0.0,
                'error': str(e)
            }

    def _extract_simple_answer(self, question: str, context: str) -> str:
        """
        Simple fallback answer extraction
        Returns the first relevant paragraph from context
        """
        # Split context into paragraphs
        paragraphs = context.split('\n\n')

        # Return first non-empty paragraph
        for para in paragraphs:
            if para.strip() and len(para.strip()) > 50:
                # Limit length
                if len(para) > 500:
                    return para[:500] + '...'
                return para.strip()

        # Fallback: return beginning of context
        if len(context) > 500:
            return context[:500] + '...'
        return context

    def answer_batch(
        self,
        questions: List[str],
        top_k: int = 5,
        return_sources: bool = False
    ) -> List[Dict[str, Any]]:
        """
        Answer multiple questions

        Args:
            questions: List of questions
            top_k: Number of documents to retrieve per question
            return_sources: Whether to return source documents

        Returns:
            List of answer dictionaries
        """
        answers = []

        for question in questions:
            answer = self.answer(question, top_k=top_k, return_sources=return_sources)
            answers.append(answer)

        return answers


if __name__ == "__main__":
    # Test the QA chain
    logging.basicConfig(level=logging.INFO)
    print("QA Chain module loaded successfully")

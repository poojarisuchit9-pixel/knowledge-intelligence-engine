"""
Summarizer Module
Handles document summarization
"""

import logging
from typing import Dict, Any, Optional, List
from transformers import pipeline
import torch

logger = logging.getLogger(__name__)


class Summarizer:
    """
    Document summarization using transformers
    """

    def __init__(
        self,
        model_name: str = "facebook/bart-large-cnn",
        device: Optional[str] = None,
        max_length: int = 150,
        min_length: int = 50
    ):
        """
        Initialize the summarizer

        Args:
            model_name: Name of the summarization model
            device: Device to run on ('cuda', 'cpu', or None for auto-detect)
            max_length: Maximum length of summary
            min_length: Minimum length of summary
        """
        self.max_length = max_length
        self.min_length = min_length

        # Auto-detect device
        if device is None:
            device = 0 if torch.cuda.is_available() else -1
        else:
            device = 0 if device == 'cuda' else -1

        self.device = device

        logger.info(f"Loading summarization model: {model_name}")

        try:
            self.summarizer_pipeline = pipeline(
                "summarization",
                model=model_name,
                device=device
            )
            logger.info("Summarization model loaded successfully")
        except Exception as e:
            logger.error(f"Error loading summarization model: {e}")
            self.summarizer_pipeline = None

    def summarize(
        self,
        text: str,
        max_length: Optional[int] = None,
        min_length: Optional[int] = None
    ) -> Dict[str, Any]:
        """
        Summarize a text

        Args:
            text: Text to summarize
            max_length: Maximum length of summary (overrides default)
            min_length: Minimum length of summary (overrides default)

        Returns:
            Dictionary with summary and metadata
        """
        try:
            if not text or not text.strip():
                return {
                    'text': text,
                    'summary': '',
                    'error': 'Empty text provided'
                }

            max_len = max_length if max_length is not None else self.max_length
            min_len = min_length if min_length is not None else self.min_length

            # Truncate text if too long
            max_input_length = 1024  # Most models have token limits
            if len(text) > max_input_length * 4:  # Rough char to token estimate
                text = text[:max_input_length * 4]
                logger.warning(f"Truncated input text to ~{max_input_length} tokens")

            logger.info(f"Summarizing text of length {len(text)}")

            if self.summarizer_pipeline:
                try:
                    result = self.summarizer_pipeline(
                        text,
                        max_length=max_len,
                        min_length=min_len,
                        do_sample=False
                    )

                    summary = result[0]['summary_text']

                except Exception as e:
                    logger.error(f"Error running summarization pipeline: {e}")
                    # Fallback to simple extraction
                    summary = self._extract_summary(text, max_len)
            else:
                # Fallback if model not loaded
                summary = self._extract_summary(text, max_len)

            return {
                'text': text,
                'summary': summary,
                'original_length': len(text),
                'summary_length': len(summary),
                'compression_ratio': len(summary) / len(text) if text else 0
            }

        except Exception as e:
            logger.error(f"Error summarizing text: {e}")
            return {
                'text': text,
                'summary': '',
                'error': str(e)
            }

    def summarize_document(
        self,
        document: Dict[str, Any],
        max_length: Optional[int] = None
    ) -> Dict[str, Any]:
        """
        Summarize a document with metadata

        Args:
            document: Document dictionary with 'text' and 'metadata' keys
            max_length: Maximum length of summary

        Returns:
            Dictionary with summary and document metadata
        """
        try:
            text = document.get('text', '')
            metadata = document.get('metadata', {})

            summary_result = self.summarize(text, max_length=max_length)

            result = {
                'summary': summary_result['summary'],
                'metadata': metadata,
                'original_length': summary_result['original_length'],
                'summary_length': summary_result['summary_length'],
                'compression_ratio': summary_result['compression_ratio']
            }

            return result

        except Exception as e:
            logger.error(f"Error summarizing document: {e}")
            return {
                'summary': '',
                'metadata': document.get('metadata', {}),
                'error': str(e)
            }

    def summarize_retrieved_documents(
        self,
        retrieval_result: Dict[str, Any],
        max_length: Optional[int] = None
    ) -> Dict[str, Any]:
        """
        Summarize retrieved documents

        Args:
            retrieval_result: Result from retriever.retrieve_with_context()
            max_length: Maximum length of summary

        Returns:
            Dictionary with summary of the context
        """
        try:
            context = retrieval_result.get('context', '')

            if not context:
                return {
                    'summary': 'No documents found to summarize.',
                    'num_sources': 0
                }

            summary_result = self.summarize(context, max_length=max_length)

            return {
                'query': retrieval_result.get('query', ''),
                'summary': summary_result['summary'],
                'num_sources': retrieval_result.get('num_sources', 0),
                'original_length': summary_result['original_length'],
                'summary_length': summary_result['summary_length'],
                'sources': retrieval_result.get('sources', [])
            }

        except Exception as e:
            logger.error(f"Error summarizing retrieved documents: {e}")
            return {
                'summary': '',
                'error': str(e)
            }

    def _extract_summary(self, text: str, max_length: int) -> str:
        """
        Simple extractive summary fallback
        Takes the first few sentences
        """
        # Split into sentences
        import re
        sentences = re.split(r'(?<=[.!?])\s+', text)

        summary_parts = []
        current_length = 0

        for sentence in sentences:
            sentence_len = len(sentence)

            if current_length + sentence_len > max_length * 4:  # Rough estimate
                break

            summary_parts.append(sentence)
            current_length += sentence_len

        summary = ' '.join(summary_parts)

        # Truncate if still too long
        if len(summary) > max_length * 5:
            summary = summary[:max_length * 5] + '...'

        return summary

    def summarize_batch(
        self,
        texts: List[str],
        max_length: Optional[int] = None
    ) -> List[Dict[str, Any]]:
        """
        Summarize multiple texts

        Args:
            texts: List of texts to summarize
            max_length: Maximum length of summaries

        Returns:
            List of summary dictionaries
        """
        summaries = []

        for text in texts:
            summary = self.summarize(text, max_length=max_length)
            summaries.append(summary)

        return summaries


if __name__ == "__main__":
    # Test the summarizer
    logging.basicConfig(level=logging.INFO)
    print("Summarizer module loaded successfully")

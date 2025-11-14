"""
Retriever Module
Handles document retrieval from the vector store
"""

import logging
from typing import List, Dict, Any, Optional
import numpy as np

logger = logging.getLogger(__name__)


class Retriever:
    """
    Retrieves relevant documents from the vector store based on queries
    """

    def __init__(
        self,
        vector_store,
        embedding_generator,
        top_k: int = 5,
        score_threshold: Optional[float] = None
    ):
        """
        Initialize the retriever

        Args:
            vector_store: VectorStore instance
            embedding_generator: EmbeddingGenerator instance
            top_k: Number of top results to retrieve
            score_threshold: Optional threshold for filtering results by score
        """
        self.vector_store = vector_store
        self.embedding_generator = embedding_generator
        self.top_k = top_k
        self.score_threshold = score_threshold

        logger.info(f"Retriever initialized with top_k={top_k}")

    def retrieve(
        self,
        query: str,
        top_k: Optional[int] = None,
        score_threshold: Optional[float] = None
    ) -> List[Dict[str, Any]]:
        """
        Retrieve relevant documents for a query

        Args:
            query: Query string
            top_k: Number of top results to retrieve (overrides default)
            score_threshold: Score threshold for filtering (overrides default)

        Returns:
            List of retrieved documents with metadata and scores
        """
        try:
            if not query or not query.strip():
                logger.warning("Empty query provided")
                return []

            # Use provided values or defaults
            k = top_k if top_k is not None else self.top_k
            threshold = score_threshold if score_threshold is not None else self.score_threshold

            # Generate query embedding
            logger.info(f"Generating embedding for query: {query[:100]}...")
            query_embedding = self.embedding_generator.generate_embedding(query)

            # Search vector store
            results = self.vector_store.search(query_embedding, k=k)

            # Filter by score threshold if provided
            if threshold is not None:
                results = [r for r in results if r['score'] <= threshold]
                logger.info(f"Filtered to {len(results)} results with score <= {threshold}")

            # Extract text from metadata if available
            for result in results:
                if 'text' not in result and 'text' in result.get('metadata', {}):
                    result['text'] = result['metadata']['text']

            logger.info(f"Retrieved {len(results)} documents for query")
            return results

        except Exception as e:
            logger.error(f"Error retrieving documents: {e}")
            return []

    def retrieve_with_context(
        self,
        query: str,
        top_k: Optional[int] = None,
        include_metadata: bool = True
    ) -> Dict[str, Any]:
        """
        Retrieve documents and format as context for LLM

        Args:
            query: Query string
            top_k: Number of top results to retrieve
            include_metadata: Whether to include metadata in context

        Returns:
            Dictionary with query, context, and sources
        """
        try:
            results = self.retrieve(query, top_k=top_k)

            if not results:
                return {
                    'query': query,
                    'context': '',
                    'sources': [],
                    'num_sources': 0
                }

            # Build context from retrieved documents
            context_parts = []
            sources = []

            for i, result in enumerate(results):
                text = result.get('text', result['metadata'].get('text', ''))

                if text:
                    context_parts.append(f"[Document {i+1}]\n{text}")

                    source = {
                        'rank': result['rank'],
                        'score': result['score'],
                        'text': text[:200] + '...' if len(text) > 200 else text
                    }

                    if include_metadata:
                        source['metadata'] = result['metadata']

                    sources.append(source)

            context = "\n\n".join(context_parts)

            return {
                'query': query,
                'context': context,
                'sources': sources,
                'num_sources': len(sources)
            }

        except Exception as e:
            logger.error(f"Error retrieving with context: {e}")
            return {
                'query': query,
                'context': '',
                'sources': [],
                'num_sources': 0,
                'error': str(e)
            }

    def get_similar_documents(
        self,
        document_id: int,
        top_k: Optional[int] = None
    ) -> List[Dict[str, Any]]:
        """
        Find documents similar to a given document

        Args:
            document_id: Index of the document in the vector store
            top_k: Number of similar documents to retrieve

        Returns:
            List of similar documents
        """
        try:
            # Get the embedding of the source document
            if document_id >= len(self.vector_store.metadata_store):
                logger.error(f"Document ID {document_id} out of range")
                return []

            # Get the text of the source document
            source_metadata = self.vector_store.metadata_store[document_id]
            source_text = source_metadata.get('text', '')

            if not source_text:
                logger.error(f"No text found for document {document_id}")
                return []

            # Retrieve similar documents (will include the source document)
            results = self.retrieve(source_text, top_k=top_k)

            # Filter out the source document
            similar_docs = [r for r in results if r['index'] != document_id]

            return similar_docs

        except Exception as e:
            logger.error(f"Error finding similar documents: {e}")
            return []


if __name__ == "__main__":
    # Test the retriever
    logging.basicConfig(level=logging.INFO)
    print("Retriever module loaded successfully")

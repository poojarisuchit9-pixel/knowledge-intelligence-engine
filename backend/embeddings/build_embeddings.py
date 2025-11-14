"""
Embeddings Generation Module
Generates vector embeddings for text chunks using sentence transformers
"""

import logging
from typing import List, Dict, Any, Optional
import numpy as np
from sentence_transformers import SentenceTransformer
import torch

logger = logging.getLogger(__name__)


class EmbeddingGenerator:
    """
    Generates embeddings for text using sentence transformers
    """

    def __init__(
        self,
        model_name: str = "sentence-transformers/all-MiniLM-L6-v2",
        device: Optional[str] = None
    ):
        """
        Initialize the embedding generator

        Args:
            model_name: Name of the sentence transformer model
            device: Device to run on ('cuda', 'cpu', or None for auto-detect)
        """
        self.model_name = model_name

        # Auto-detect device if not specified
        if device is None:
            device = 'cuda' if torch.cuda.is_available() else 'cpu'

        self.device = device

        logger.info(f"Loading embedding model: {model_name} on {device}")

        try:
            self.model = SentenceTransformer(model_name, device=device)
            self.embedding_dim = self.model.get_sentence_embedding_dimension()
            logger.info(f"Model loaded successfully. Embedding dimension: {self.embedding_dim}")
        except Exception as e:
            logger.error(f"Error loading model: {e}")
            raise

    def generate_embedding(self, text: str) -> np.ndarray:
        """
        Generate embedding for a single text

        Args:
            text: Input text

        Returns:
            Embedding vector as numpy array
        """
        try:
            if not text or not text.strip():
                logger.warning("Empty text provided for embedding")
                return np.zeros(self.embedding_dim)

            embedding = self.model.encode(
                text,
                convert_to_numpy=True,
                show_progress_bar=False
            )

            return embedding

        except Exception as e:
            logger.error(f"Error generating embedding: {e}")
            return np.zeros(self.embedding_dim)

    def generate_embeddings_batch(
        self,
        texts: List[str],
        batch_size: int = 32,
        show_progress: bool = True
    ) -> np.ndarray:
        """
        Generate embeddings for multiple texts in batches

        Args:
            texts: List of input texts
            batch_size: Batch size for encoding
            show_progress: Whether to show progress bar

        Returns:
            Array of embeddings
        """
        try:
            if not texts:
                logger.warning("Empty text list provided for embedding")
                return np.array([])

            logger.info(f"Generating embeddings for {len(texts)} texts")

            embeddings = self.model.encode(
                texts,
                batch_size=batch_size,
                convert_to_numpy=True,
                show_progress_bar=show_progress
            )

            logger.info(f"Generated {len(embeddings)} embeddings")
            return embeddings

        except Exception as e:
            logger.error(f"Error generating batch embeddings: {e}")
            return np.zeros((len(texts), self.embedding_dim))

    def generate_embeddings_for_chunks(
        self,
        chunks: List[Dict[str, Any]],
        batch_size: int = 32,
        show_progress: bool = True
    ) -> List[Dict[str, Any]]:
        """
        Generate embeddings for a list of chunk dictionaries

        Args:
            chunks: List of chunk dictionaries with 'text' and 'metadata' keys
            batch_size: Batch size for encoding
            show_progress: Whether to show progress bar

        Returns:
            List of chunks with added 'embedding' key
        """
        try:
            if not chunks:
                logger.warning("Empty chunk list provided")
                return []

            # Extract texts
            texts = [chunk['text'] for chunk in chunks]

            # Generate embeddings
            embeddings = self.generate_embeddings_batch(
                texts,
                batch_size=batch_size,
                show_progress=show_progress
            )

            # Add embeddings to chunks
            enriched_chunks = []
            for i, chunk in enumerate(chunks):
                enriched_chunk = chunk.copy()
                enriched_chunk['embedding'] = embeddings[i]
                enriched_chunk['metadata']['embedding_model'] = self.model_name
                enriched_chunk['metadata']['embedding_dim'] = self.embedding_dim
                enriched_chunks.append(enriched_chunk)

            logger.info(f"Added embeddings to {len(enriched_chunks)} chunks")
            return enriched_chunks

        except Exception as e:
            logger.error(f"Error generating embeddings for chunks: {e}")
            return chunks

    def get_embedding_dimension(self) -> int:
        """Get the dimension of the embeddings"""
        return self.embedding_dim

    def get_model_info(self) -> Dict[str, Any]:
        """Get information about the embedding model"""
        return {
            'model_name': self.model_name,
            'embedding_dim': self.embedding_dim,
            'device': self.device,
            'max_seq_length': self.model.max_seq_length
        }


if __name__ == "__main__":
    # Test the embedding generator
    logging.basicConfig(level=logging.INFO)

    generator = EmbeddingGenerator()

    # Test single embedding
    text = "This is a test sentence for embedding generation."
    embedding = generator.generate_embedding(text)
    print(f"Generated embedding with shape: {embedding.shape}")

    # Test batch embeddings
    texts = [
        "First document about machine learning.",
        "Second document about natural language processing.",
        "Third document about information retrieval."
    ]
    embeddings = generator.generate_embeddings_batch(texts, show_progress=False)
    print(f"Generated {len(embeddings)} embeddings")

    # Test chunk embeddings
    chunks = [
        {'text': text, 'metadata': {'chunk_index': i}}
        for i, text in enumerate(texts)
    ]
    enriched_chunks = generator.generate_embeddings_for_chunks(chunks, show_progress=False)
    print(f"Enriched {len(enriched_chunks)} chunks with embeddings")

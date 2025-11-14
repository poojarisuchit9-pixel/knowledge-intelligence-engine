"""
Vector Store Module
Handles FAISS vector store operations for embedding storage and retrieval
"""

import logging
from pathlib import Path
from typing import List, Dict, Any, Optional, Tuple
import numpy as np
import faiss
import json
import pickle
from datetime import datetime

logger = logging.getLogger(__name__)


class VectorStore:
    """
    FAISS-based vector store for document embeddings
    """

    def __init__(
        self,
        embedding_dim: int,
        index_type: str = "flatl2",
        metric: str = "l2"
    ):
        """
        Initialize the vector store

        Args:
            embedding_dim: Dimension of the embeddings
            index_type: Type of FAISS index ('flatl2', 'flatip', 'ivfflat')
            metric: Distance metric ('l2' or 'ip' for inner product)
        """
        self.embedding_dim = embedding_dim
        self.index_type = index_type
        self.metric = metric

        # Initialize FAISS index
        if index_type == "flatl2":
            self.index = faiss.IndexFlatL2(embedding_dim)
        elif index_type == "flatip":
            self.index = faiss.IndexFlatIP(embedding_dim)
        elif index_type == "ivfflat":
            # IVF index with 100 clusters for larger datasets
            quantizer = faiss.IndexFlatL2(embedding_dim)
            self.index = faiss.IndexIVFFlat(quantizer, embedding_dim, 100, faiss.METRIC_L2)
            self.needs_training = True
        else:
            logger.warning(f"Unknown index type {index_type}, using FlatL2")
            self.index = faiss.IndexFlatL2(embedding_dim)

        # Store metadata for each vector
        self.metadata_store = []
        self.document_count = 0

        logger.info(f"Initialized VectorStore: dim={embedding_dim}, type={index_type}")

    def add_embeddings(
        self,
        embeddings: np.ndarray,
        metadata: List[Dict[str, Any]]
    ):
        """
        Add embeddings to the vector store

        Args:
            embeddings: Array of embeddings (shape: [n, embedding_dim])
            metadata: List of metadata dictionaries for each embedding
        """
        try:
            if len(embeddings) != len(metadata):
                raise ValueError("Number of embeddings must match number of metadata entries")

            # Ensure embeddings are in the correct format
            embeddings = np.array(embeddings).astype('float32')

            if embeddings.shape[1] != self.embedding_dim:
                raise ValueError(f"Embedding dimension mismatch: expected {self.embedding_dim}, got {embeddings.shape[1]}")

            # Train index if needed (for IVF)
            if hasattr(self, 'needs_training') and self.needs_training:
                if len(embeddings) >= 100:  # Need enough samples for training
                    logger.info("Training IVF index...")
                    self.index.train(embeddings)
                    self.needs_training = False
                else:
                    logger.warning("Not enough samples to train IVF index, collecting more data")
                    return

            # Add to index
            self.index.add(embeddings)

            # Store metadata
            self.metadata_store.extend(metadata)

            self.document_count += len(embeddings)

            logger.info(f"Added {len(embeddings)} embeddings to vector store. Total: {self.document_count}")

        except Exception as e:
            logger.error(f"Error adding embeddings to vector store: {e}")
            raise

    def search(
        self,
        query_embedding: np.ndarray,
        k: int = 5
    ) -> List[Dict[str, Any]]:
        """
        Search for similar embeddings

        Args:
            query_embedding: Query embedding vector
            k: Number of results to return

        Returns:
            List of results with metadata and scores
        """
        try:
            # Ensure query is in correct format
            query_embedding = np.array(query_embedding).astype('float32').reshape(1, -1)

            if query_embedding.shape[1] != self.embedding_dim:
                raise ValueError(f"Query embedding dimension mismatch: expected {self.embedding_dim}, got {query_embedding.shape[1]}")

            # Check if index has data
            if self.index.ntotal == 0:
                logger.warning("Vector store is empty")
                return []

            # Perform search
            k = min(k, self.index.ntotal)  # Don't search for more than available
            distances, indices = self.index.search(query_embedding, k)

            # Prepare results
            results = []
            for i, (idx, distance) in enumerate(zip(indices[0], distances[0])):
                if idx < len(self.metadata_store):
                    result = {
                        'rank': i + 1,
                        'score': float(distance),
                        'metadata': self.metadata_store[idx],
                        'index': int(idx)
                    }
                    results.append(result)

            logger.info(f"Found {len(results)} results for query")
            return results

        except Exception as e:
            logger.error(f"Error searching vector store: {e}")
            return []

    def save(self, save_dir: str):
        """
        Save the vector store to disk

        Args:
            save_dir: Directory to save the vector store
        """
        try:
            save_dir = Path(save_dir)
            save_dir.mkdir(parents=True, exist_ok=True)

            # Save FAISS index
            index_path = save_dir / "faiss_index.bin"
            faiss.write_index(self.index, str(index_path))

            # Save metadata
            metadata_path = save_dir / "metadata.pkl"
            with open(metadata_path, 'wb') as f:
                pickle.dump(self.metadata_store, f)

            # Save config
            config = {
                'embedding_dim': self.embedding_dim,
                'index_type': self.index_type,
                'metric': self.metric,
                'document_count': self.document_count,
                'saved_at': datetime.utcnow().isoformat()
            }
            config_path = save_dir / "config.json"
            with open(config_path, 'w') as f:
                json.dump(config, f, indent=2)

            logger.info(f"Saved vector store to {save_dir}")

        except Exception as e:
            logger.error(f"Error saving vector store: {e}")
            raise

    def load(self, load_dir: str):
        """
        Load the vector store from disk

        Args:
            load_dir: Directory to load the vector store from
        """
        try:
            load_dir = Path(load_dir)

            if not load_dir.exists():
                raise FileNotFoundError(f"Vector store directory not found: {load_dir}")

            # Load config
            config_path = load_dir / "config.json"
            with open(config_path, 'r') as f:
                config = json.load(f)

            # Verify dimension matches
            if config['embedding_dim'] != self.embedding_dim:
                raise ValueError(f"Embedding dimension mismatch: expected {self.embedding_dim}, got {config['embedding_dim']}")

            # Load FAISS index
            index_path = load_dir / "faiss_index.bin"
            self.index = faiss.read_index(str(index_path))

            # Load metadata
            metadata_path = load_dir / "metadata.pkl"
            with open(metadata_path, 'rb') as f:
                self.metadata_store = pickle.load(f)

            self.document_count = config['document_count']

            logger.info(f"Loaded vector store from {load_dir}. Document count: {self.document_count}")

        except Exception as e:
            logger.error(f"Error loading vector store: {e}")
            raise

    def get_stats(self) -> Dict[str, Any]:
        """Get statistics about the vector store"""
        return {
            'total_vectors': self.index.ntotal,
            'embedding_dim': self.embedding_dim,
            'index_type': self.index_type,
            'metric': self.metric,
            'document_count': self.document_count,
            'metadata_entries': len(self.metadata_store)
        }

    def clear(self):
        """Clear all data from the vector store"""
        # Re-initialize index
        if self.index_type == "flatl2":
            self.index = faiss.IndexFlatL2(self.embedding_dim)
        elif self.index_type == "flatip":
            self.index = faiss.IndexFlatIP(self.embedding_dim)
        else:
            self.index = faiss.IndexFlatL2(self.embedding_dim)

        self.metadata_store = []
        self.document_count = 0

        logger.info("Cleared vector store")


if __name__ == "__main__":
    # Test the vector store
    logging.basicConfig(level=logging.INFO)

    # Create test embeddings
    embedding_dim = 384
    num_vectors = 100

    vs = VectorStore(embedding_dim)

    # Add some test vectors
    embeddings = np.random.randn(num_vectors, embedding_dim).astype('float32')
    metadata = [{'id': i, 'text': f'Document {i}'} for i in range(num_vectors)]

    vs.add_embeddings(embeddings, metadata)

    # Search
    query = np.random.randn(embedding_dim).astype('float32')
    results = vs.search(query, k=5)

    print(f"Found {len(results)} results")
    for result in results:
        print(f"Rank {result['rank']}: {result['metadata']['text']} (score: {result['score']:.4f})")

    # Test save/load
    vs.save('/tmp/test_vectorstore')
    print("Saved vector store")

    vs2 = VectorStore(embedding_dim)
    vs2.load('/tmp/test_vectorstore')
    print(f"Loaded vector store: {vs2.get_stats()}")

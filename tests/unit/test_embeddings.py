"""
Unit tests for embeddings and vector store
"""

import unittest
import sys
from pathlib import Path
import numpy as np
import tempfile
import os

# Add backend to path
sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from backend.embeddings.build_embeddings import EmbeddingGenerator
from backend.embeddings.vector_store import VectorStore


class TestEmbeddingGenerator(unittest.TestCase):
    """Test cases for EmbeddingGenerator"""

    @classmethod
    def setUpClass(cls):
        """Set up class fixtures - load model once"""
        cls.generator = EmbeddingGenerator()

    def test_initialization(self):
        """Test generator initialization"""
        self.assertIsNotNone(self.generator.model)
        self.assertGreater(self.generator.embedding_dim, 0)

    def test_generate_single_embedding(self):
        """Test generating a single embedding"""
        text = "This is a test sentence."
        embedding = self.generator.generate_embedding(text)

        self.assertIsInstance(embedding, np.ndarray)
        self.assertEqual(len(embedding.shape), 1)
        self.assertEqual(embedding.shape[0], self.generator.embedding_dim)

    def test_generate_empty_embedding(self):
        """Test generating embedding for empty text"""
        embedding = self.generator.generate_embedding("")
        self.assertIsInstance(embedding, np.ndarray)
        self.assertEqual(embedding.shape[0], self.generator.embedding_dim)

    def test_generate_batch_embeddings(self):
        """Test generating batch embeddings"""
        texts = [
            "First test sentence.",
            "Second test sentence.",
            "Third test sentence."
        ]

        embeddings = self.generator.generate_embeddings_batch(texts, show_progress=False)

        self.assertEqual(len(embeddings), 3)
        self.assertEqual(embeddings.shape[1], self.generator.embedding_dim)

    def test_generate_embeddings_for_chunks(self):
        """Test generating embeddings for chunks"""
        chunks = [
            {'text': 'Chunk 1', 'metadata': {'index': 0}},
            {'text': 'Chunk 2', 'metadata': {'index': 1}}
        ]

        enriched = self.generator.generate_embeddings_for_chunks(chunks, show_progress=False)

        self.assertEqual(len(enriched), 2)
        for chunk in enriched:
            self.assertIn('embedding', chunk)
            self.assertIsInstance(chunk['embedding'], np.ndarray)


class TestVectorStore(unittest.TestCase):
    """Test cases for VectorStore"""

    def setUp(self):
        """Set up test fixtures"""
        self.embedding_dim = 384
        self.vector_store = VectorStore(self.embedding_dim)
        self.temp_dir = tempfile.mkdtemp()

    def tearDown(self):
        """Clean up"""
        import shutil
        if os.path.exists(self.temp_dir):
            shutil.rmtree(self.temp_dir)

    def test_initialization(self):
        """Test vector store initialization"""
        self.assertEqual(self.vector_store.embedding_dim, self.embedding_dim)
        self.assertIsNotNone(self.vector_store.index)

    def test_add_embeddings(self):
        """Test adding embeddings"""
        embeddings = np.random.randn(10, self.embedding_dim).astype('float32')
        metadata = [{'id': i, 'text': f'Text {i}'} for i in range(10)]

        self.vector_store.add_embeddings(embeddings, metadata)

        stats = self.vector_store.get_stats()
        self.assertEqual(stats['total_vectors'], 10)

    def test_search(self):
        """Test searching"""
        # Add some vectors
        embeddings = np.random.randn(10, self.embedding_dim).astype('float32')
        metadata = [{'id': i, 'text': f'Text {i}'} for i in range(10)]
        self.vector_store.add_embeddings(embeddings, metadata)

        # Search
        query = np.random.randn(self.embedding_dim).astype('float32')
        results = self.vector_store.search(query, k=5)

        self.assertEqual(len(results), 5)
        for result in results:
            self.assertIn('rank', result)
            self.assertIn('score', result)
            self.assertIn('metadata', result)

    def test_save_load(self):
        """Test saving and loading"""
        # Add some vectors
        embeddings = np.random.randn(5, self.embedding_dim).astype('float32')
        metadata = [{'id': i} for i in range(5)]
        self.vector_store.add_embeddings(embeddings, metadata)

        # Save
        save_path = Path(self.temp_dir) / "vectorstore"
        self.vector_store.save(str(save_path))

        # Load into new vector store
        new_vs = VectorStore(self.embedding_dim)
        new_vs.load(str(save_path))

        # Verify
        self.assertEqual(new_vs.get_stats()['total_vectors'], 5)

    def test_clear(self):
        """Test clearing vector store"""
        embeddings = np.random.randn(5, self.embedding_dim).astype('float32')
        metadata = [{'id': i} for i in range(5)]
        self.vector_store.add_embeddings(embeddings, metadata)

        self.vector_store.clear()

        stats = self.vector_store.get_stats()
        self.assertEqual(stats['total_vectors'], 0)


if __name__ == '__main__':
    unittest.main()

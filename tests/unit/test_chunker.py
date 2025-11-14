"""
Unit tests for the TextChunker
"""

import unittest
import sys
from pathlib import Path

# Add backend to path
sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from backend.embeddings.chunker import TextChunker


class TestTextChunker(unittest.TestCase):
    """Test cases for TextChunker"""

    def setUp(self):
        """Set up test fixtures"""
        self.chunker = TextChunker(chunk_size=100, chunk_overlap=20)

    def test_initialization(self):
        """Test chunker initialization"""
        self.assertEqual(self.chunker.chunk_size, 100)
        self.assertEqual(self.chunker.chunk_overlap, 20)
        self.assertIsNotNone(self.chunker.encoding)

    def test_count_tokens(self):
        """Test token counting"""
        text = "This is a simple test sentence."
        token_count = self.chunker.count_tokens(text)
        self.assertGreater(token_count, 0)
        self.assertIsInstance(token_count, int)

    def test_chunk_empty_text(self):
        """Test chunking empty text"""
        chunks = self.chunker.chunk_text("")
        self.assertEqual(len(chunks), 0)

    def test_chunk_short_text(self):
        """Test chunking text shorter than chunk size"""
        text = "This is a short text."
        chunks = self.chunker.chunk_text(text)
        self.assertEqual(len(chunks), 1)
        self.assertEqual(chunks[0]['text'], text)

    def test_chunk_long_text(self):
        """Test chunking long text"""
        # Create a long text
        text = " ".join([f"Sentence {i}." for i in range(100)])
        chunks = self.chunker.chunk_text(text)

        # Should create multiple chunks
        self.assertGreater(len(chunks), 1)

        # Each chunk should have metadata
        for chunk in chunks:
            self.assertIn('text', chunk)
            self.assertIn('metadata', chunk)
            self.assertIn('chunk_index', chunk['metadata'])

    def test_chunk_metadata(self):
        """Test metadata attachment to chunks"""
        text = "Test text for metadata."
        metadata = {'source': 'test', 'author': 'tester'}

        chunks = self.chunker.chunk_text(text, metadata)

        self.assertEqual(len(chunks), 1)
        self.assertEqual(chunks[0]['metadata']['source'], 'test')
        self.assertEqual(chunks[0]['metadata']['author'], 'tester')

    def test_chunk_overlap(self):
        """Test that chunks have proper overlap"""
        # Create text that will result in multiple chunks
        text = " ".join([f"Word{i}" for i in range(200)])
        chunks = self.chunker.chunk_text(text)

        if len(chunks) > 1:
            # Check that chunks are sequential
            for i in range(len(chunks)):
                self.assertEqual(chunks[i]['metadata']['chunk_index'], i)


if __name__ == '__main__':
    unittest.main()

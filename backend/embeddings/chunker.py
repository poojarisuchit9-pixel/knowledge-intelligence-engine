"""
Text Chunking Module
Splits documents into retrieval-friendly chunks with overlap
"""

import logging
from typing import List, Dict, Any
import re
import tiktoken

logger = logging.getLogger(__name__)


class TextChunker:
    """
    Splits text into chunks for embedding and retrieval
    """

    def __init__(
        self,
        chunk_size: int = 800,
        chunk_overlap: int = 100,
        encoding_name: str = "cl100k_base"
    ):
        """
        Initialize the text chunker

        Args:
            chunk_size: Target size of each chunk in tokens
            chunk_overlap: Number of tokens to overlap between chunks
            encoding_name: Name of the tiktoken encoding to use
        """
        self.chunk_size = chunk_size
        self.chunk_overlap = chunk_overlap

        try:
            self.encoding = tiktoken.get_encoding(encoding_name)
        except Exception as e:
            logger.warning(f"Could not load encoding {encoding_name}: {e}. Using cl100k_base")
            self.encoding = tiktoken.get_encoding("cl100k_base")

        logger.info(f"TextChunker initialized: chunk_size={chunk_size}, overlap={chunk_overlap}")

    def count_tokens(self, text: str) -> int:
        """Count the number of tokens in text"""
        try:
            return len(self.encoding.encode(text))
        except Exception as e:
            logger.warning(f"Error counting tokens: {e}. Falling back to word count.")
            # Fallback: approximate 1 token per 0.75 words
            return int(len(text.split()) * 1.33)

    def chunk_text(self, text: str, metadata: Dict[str, Any] = None) -> List[Dict[str, Any]]:
        """
        Split text into overlapping chunks

        Args:
            text: Text to chunk
            metadata: Optional metadata to attach to each chunk

        Returns:
            List of chunk dictionaries with text and metadata
        """
        if not text or not text.strip():
            logger.warning("Empty text provided for chunking")
            return []

        metadata = metadata or {}

        # Split into paragraphs first
        paragraphs = self._split_into_paragraphs(text)

        chunks = []
        current_chunk = []
        current_size = 0

        for para in paragraphs:
            para_tokens = self.count_tokens(para)

            # If a single paragraph is larger than chunk size, split it further
            if para_tokens > self.chunk_size:
                # First, add current chunk if it exists
                if current_chunk:
                    chunk_text = "\n\n".join(current_chunk)
                    chunks.append(self._create_chunk_dict(chunk_text, len(chunks), metadata))
                    current_chunk = []
                    current_size = 0

                # Split the large paragraph into sentences
                sentences = self._split_into_sentences(para)
                for sentence in sentences:
                    sentence_tokens = self.count_tokens(sentence)

                    if sentence_tokens > self.chunk_size:
                        # Split by tokens if sentence is still too large
                        sub_chunks = self._split_by_tokens(sentence)
                        for sub_chunk in sub_chunks:
                            chunks.append(self._create_chunk_dict(sub_chunk, len(chunks), metadata))
                    else:
                        if current_size + sentence_tokens > self.chunk_size:
                            if current_chunk:
                                chunk_text = " ".join(current_chunk)
                                chunks.append(self._create_chunk_dict(chunk_text, len(chunks), metadata))

                                # Keep overlap
                                overlap_text = self._get_overlap_text(current_chunk)
                                current_chunk = [overlap_text, sentence] if overlap_text else [sentence]
                                current_size = self.count_tokens(" ".join(current_chunk))
                            else:
                                current_chunk = [sentence]
                                current_size = sentence_tokens
                        else:
                            current_chunk.append(sentence)
                            current_size += sentence_tokens

            # Normal case: paragraph fits within chunk size
            elif current_size + para_tokens > self.chunk_size:
                # Save current chunk
                if current_chunk:
                    chunk_text = "\n\n".join(current_chunk)
                    chunks.append(self._create_chunk_dict(chunk_text, len(chunks), metadata))

                # Start new chunk with overlap
                overlap_text = self._get_overlap_text(current_chunk)
                current_chunk = [overlap_text, para] if overlap_text else [para]
                current_size = self.count_tokens("\n\n".join(current_chunk))
            else:
                current_chunk.append(para)
                current_size += para_tokens

        # Add remaining chunk
        if current_chunk:
            chunk_text = "\n\n".join(current_chunk)
            chunks.append(self._create_chunk_dict(chunk_text, len(chunks), metadata))

        logger.info(f"Created {len(chunks)} chunks from {self.count_tokens(text)} tokens")
        return chunks

    def _split_into_paragraphs(self, text: str) -> List[str]:
        """Split text into paragraphs"""
        # Split by double newlines or more
        paragraphs = re.split(r'\n\s*\n', text)
        # Filter out empty paragraphs
        return [p.strip() for p in paragraphs if p.strip()]

    def _split_into_sentences(self, text: str) -> List[str]:
        """Split text into sentences"""
        # Simple sentence splitter
        sentences = re.split(r'(?<=[.!?])\s+', text)
        return [s.strip() for s in sentences if s.strip()]

    def _split_by_tokens(self, text: str) -> List[str]:
        """Split text by token count when it's too large"""
        tokens = self.encoding.encode(text)
        chunks = []

        start = 0
        while start < len(tokens):
            end = min(start + self.chunk_size, len(tokens))
            chunk_tokens = tokens[start:end]
            chunk_text = self.encoding.decode(chunk_tokens)
            chunks.append(chunk_text)
            start = end - self.chunk_overlap

        return chunks

    def _get_overlap_text(self, chunks: List[str]) -> str:
        """Get overlap text from previous chunks"""
        if not chunks:
            return ""

        # Take last portion of the combined chunks for overlap
        combined = "\n\n".join(chunks)
        tokens = self.encoding.encode(combined)

        if len(tokens) <= self.chunk_overlap:
            return combined

        overlap_tokens = tokens[-self.chunk_overlap:]
        return self.encoding.decode(overlap_tokens)

    def _create_chunk_dict(self, text: str, chunk_index: int, metadata: Dict[str, Any]) -> Dict[str, Any]:
        """Create a chunk dictionary with text and metadata"""
        chunk_metadata = metadata.copy()
        chunk_metadata.update({
            'chunk_index': chunk_index,
            'chunk_size': self.count_tokens(text),
            'char_count': len(text),
            'word_count': len(text.split())
        })

        return {
            'text': text,
            'metadata': chunk_metadata
        }


if __name__ == "__main__":
    # Test the chunker
    logging.basicConfig(level=logging.INFO)
    chunker = TextChunker(chunk_size=500, chunk_overlap=50)

    sample_text = """
    This is a sample document. It contains multiple paragraphs.
    Each paragraph will be processed separately.

    The chunker will create overlapping chunks to ensure context is preserved.
    This is important for retrieval quality.

    Large documents will be split into manageable pieces for embedding.
    """

    chunks = chunker.chunk_text(sample_text, {'source': 'test'})
    print(f"Created {len(chunks)} chunks")
    for i, chunk in enumerate(chunks):
        print(f"Chunk {i}: {chunk['metadata']['chunk_size']} tokens")

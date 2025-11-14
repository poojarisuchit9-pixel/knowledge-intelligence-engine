"""
TXT Parser Module
Extracts text and metadata from plain text documents
"""

import logging
from pathlib import Path
from typing import Dict, Any
from datetime import datetime
import chardet

logger = logging.getLogger(__name__)


class TXTParser:
    """Parser for plain text documents"""

    def __init__(self):
        self.supported_extensions = ['.txt', '.md', '.log', '.csv', '.json', '.xml']

    def parse(self, file_path: str) -> Dict[str, Any]:
        """
        Parse a text file and extract text and metadata

        Args:
            file_path: Path to the text file

        Returns:
            Dictionary containing extracted text and metadata
        """
        try:
            file_path = Path(file_path)

            if not file_path.exists():
                raise FileNotFoundError(f"File not found: {file_path}")

            if file_path.suffix.lower() not in self.supported_extensions:
                raise ValueError(f"Unsupported file type: {file_path.suffix}")

            logger.info(f"Parsing TXT: {file_path}")

            # Detect encoding
            with open(file_path, 'rb') as file:
                raw_data = file.read()
                detected = chardet.detect(raw_data)
                encoding = detected['encoding'] or 'utf-8'
                confidence = detected['confidence']

            # Read file with detected encoding
            try:
                with open(file_path, 'r', encoding=encoding) as file:
                    text = file.read()
            except UnicodeDecodeError:
                # Fallback to utf-8 with error handling
                with open(file_path, 'r', encoding='utf-8', errors='ignore') as file:
                    text = file.read()
                encoding = 'utf-8 (with errors ignored)'
                confidence = 0.5

            # Count lines
            lines = text.split('\n')
            non_empty_lines = [line for line in lines if line.strip()]

            # Extract metadata
            metadata = {
                'file_name': file_path.name,
                'file_path': str(file_path.absolute()),
                'file_type': 'txt',
                'file_extension': file_path.suffix.lower(),
                'file_size': file_path.stat().st_size,
                'encoding': encoding,
                'encoding_confidence': confidence,
                'num_lines': len(lines),
                'num_non_empty_lines': len(non_empty_lines),
                'parsed_at': datetime.utcnow().isoformat(),
                'char_count': len(text),
                'word_count': len(text.split())
            }

            logger.info(f"Successfully parsed TXT: {file_path.name} ({metadata['num_lines']} lines)")

            return {
                'text': text,
                'metadata': metadata,
                'success': True
            }

        except Exception as e:
            logger.error(f"Error parsing TXT {file_path}: {e}")
            return {
                'text': '',
                'metadata': {'file_name': str(file_path), 'error': str(e)},
                'success': False,
                'error': str(e)
            }

    def is_supported(self, file_path: str) -> bool:
        """Check if file type is supported"""
        return Path(file_path).suffix.lower() in self.supported_extensions


if __name__ == "__main__":
    # Test the parser
    logging.basicConfig(level=logging.INFO)
    parser = TXTParser()
    print("TXT Parser initialized successfully")

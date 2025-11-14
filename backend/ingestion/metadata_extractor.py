"""
Metadata Extractor Module
Orchestrates document parsing and metadata extraction
"""

import logging
from pathlib import Path
from typing import Dict, Any, Optional
import json
from datetime import datetime

from .pdf_parser import PDFParser
from .docx_parser import DOCXParser
from .txt_parser import TXTParser
from .html_parser import HTMLParser
from .email_parser import EmailParser

logger = logging.getLogger(__name__)


class MetadataExtractor:
    """Orchestrates document parsing across different file types"""

    def __init__(self):
        self.parsers = {
            'pdf': PDFParser(),
            'docx': DOCXParser(),
            'txt': TXTParser(),
            'html': HTMLParser(),
            'email': EmailParser()
        }

    def extract(self, file_path: str) -> Dict[str, Any]:
        """
        Extract text and metadata from a document

        Args:
            file_path: Path to the document

        Returns:
            Dictionary containing extracted text and metadata
        """
        try:
            file_path = Path(file_path)

            if not file_path.exists():
                raise FileNotFoundError(f"File not found: {file_path}")

            logger.info(f"Extracting metadata from: {file_path}")

            # Determine parser based on file extension
            extension = file_path.suffix.lower()

            parser = None
            if extension == '.pdf':
                parser = self.parsers['pdf']
            elif extension == '.docx':
                parser = self.parsers['docx']
            elif extension in ['.txt', '.md', '.log', '.csv', '.json', '.xml']:
                parser = self.parsers['txt']
            elif extension in ['.html', '.htm']:
                parser = self.parsers['html']
            elif extension == '.eml':
                parser = self.parsers['email']
            else:
                # Try text parser as fallback
                logger.warning(f"Unknown file type {extension}, trying text parser")
                parser = self.parsers['txt']

            # Parse document
            result = parser.parse(str(file_path))

            return result

        except Exception as e:
            logger.error(f"Error extracting metadata from {file_path}: {e}")
            return {
                'text': '',
                'metadata': {
                    'file_name': str(file_path),
                    'error': str(e),
                    'parsed_at': datetime.utcnow().isoformat()
                },
                'success': False,
                'error': str(e)
            }

    def extract_batch(self, file_paths: list) -> Dict[str, Dict[str, Any]]:
        """
        Extract metadata from multiple documents

        Args:
            file_paths: List of file paths

        Returns:
            Dictionary mapping file paths to extraction results
        """
        results = {}

        for file_path in file_paths:
            try:
                result = self.extract(file_path)
                results[str(file_path)] = result
            except Exception as e:
                logger.error(f"Error processing {file_path}: {e}")
                results[str(file_path)] = {
                    'text': '',
                    'metadata': {'file_name': str(file_path), 'error': str(e)},
                    'success': False,
                    'error': str(e)
                }

        return results

    def save_metadata(self, metadata: Dict[str, Any], output_path: str):
        """
        Save metadata to JSON file

        Args:
            metadata: Metadata dictionary
            output_path: Path to save metadata
        """
        try:
            output_path = Path(output_path)
            output_path.parent.mkdir(parents=True, exist_ok=True)

            with open(output_path, 'w', encoding='utf-8') as f:
                json.dump(metadata, f, indent=2, ensure_ascii=False)

            logger.info(f"Saved metadata to: {output_path}")

        except Exception as e:
            logger.error(f"Error saving metadata to {output_path}: {e}")
            raise

    def load_metadata(self, metadata_path: str) -> Dict[str, Any]:
        """
        Load metadata from JSON file

        Args:
            metadata_path: Path to metadata file

        Returns:
            Metadata dictionary
        """
        try:
            with open(metadata_path, 'r', encoding='utf-8') as f:
                metadata = json.load(f)
            return metadata

        except Exception as e:
            logger.error(f"Error loading metadata from {metadata_path}: {e}")
            raise


if __name__ == "__main__":
    # Test the extractor
    logging.basicConfig(level=logging.INFO)
    extractor = MetadataExtractor()
    print("Metadata Extractor initialized successfully")
    print(f"Supported parsers: {list(extractor.parsers.keys())}")

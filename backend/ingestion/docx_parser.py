"""
DOCX Parser Module
Extracts text and metadata from Microsoft Word documents
"""

import logging
from pathlib import Path
from typing import Dict, Any
from docx import Document
from datetime import datetime

logger = logging.getLogger(__name__)


class DOCXParser:
    """Parser for DOCX documents"""

    def __init__(self):
        self.supported_extensions = ['.docx']

    def parse(self, file_path: str) -> Dict[str, Any]:
        """
        Parse a DOCX file and extract text and metadata

        Args:
            file_path: Path to the DOCX file

        Returns:
            Dictionary containing extracted text and metadata
        """
        try:
            file_path = Path(file_path)

            if not file_path.exists():
                raise FileNotFoundError(f"File not found: {file_path}")

            if file_path.suffix.lower() not in self.supported_extensions:
                raise ValueError(f"Unsupported file type: {file_path.suffix}")

            logger.info(f"Parsing DOCX: {file_path}")

            doc = Document(file_path)

            # Extract text from paragraphs
            text_content = []
            for para in doc.paragraphs:
                if para.text.strip():
                    text_content.append(para.text)

            # Extract text from tables
            for table in doc.tables:
                for row in table.rows:
                    row_text = []
                    for cell in row.cells:
                        if cell.text.strip():
                            row_text.append(cell.text.strip())
                    if row_text:
                        text_content.append(" | ".join(row_text))

            full_text = "\n\n".join(text_content)

            # Extract metadata
            metadata = {
                'file_name': file_path.name,
                'file_path': str(file_path.absolute()),
                'file_type': 'docx',
                'file_size': file_path.stat().st_size,
                'num_paragraphs': len(doc.paragraphs),
                'num_tables': len(doc.tables),
                'parsed_at': datetime.utcnow().isoformat(),
                'char_count': len(full_text),
                'word_count': len(full_text.split())
            }

            # Extract core properties if available
            try:
                core_props = doc.core_properties
                metadata.update({
                    'title': core_props.title or '',
                    'author': core_props.author or '',
                    'subject': core_props.subject or '',
                    'keywords': core_props.keywords or '',
                    'comments': core_props.comments or '',
                    'category': core_props.category or '',
                    'created': core_props.created.isoformat() if core_props.created else '',
                    'modified': core_props.modified.isoformat() if core_props.modified else '',
                    'last_modified_by': core_props.last_modified_by or ''
                })
            except Exception as e:
                logger.warning(f"Could not extract core properties: {e}")

            logger.info(f"Successfully parsed DOCX: {file_path.name} ({metadata['num_paragraphs']} paragraphs)")

            return {
                'text': full_text,
                'metadata': metadata,
                'success': True
            }

        except Exception as e:
            logger.error(f"Error parsing DOCX {file_path}: {e}")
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
    parser = DOCXParser()
    print("DOCX Parser initialized successfully")

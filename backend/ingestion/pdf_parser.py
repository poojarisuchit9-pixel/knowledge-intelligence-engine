"""
PDF Parser Module
Extracts text and metadata from PDF documents
"""

import logging
from pathlib import Path
from typing import Dict, Any
import PyPDF2
from datetime import datetime

logger = logging.getLogger(__name__)


class PDFParser:
    """Parser for PDF documents"""

    def __init__(self):
        self.supported_extensions = ['.pdf']

    def parse(self, file_path: str) -> Dict[str, Any]:
        """
        Parse a PDF file and extract text and metadata

        Args:
            file_path: Path to the PDF file

        Returns:
            Dictionary containing extracted text and metadata
        """
        try:
            file_path = Path(file_path)

            if not file_path.exists():
                raise FileNotFoundError(f"File not found: {file_path}")

            if file_path.suffix.lower() not in self.supported_extensions:
                raise ValueError(f"Unsupported file type: {file_path.suffix}")

            logger.info(f"Parsing PDF: {file_path}")

            with open(file_path, 'rb') as file:
                pdf_reader = PyPDF2.PdfReader(file)

                # Extract text from all pages
                text_content = []
                for page_num, page in enumerate(pdf_reader.pages):
                    try:
                        text = page.extract_text()
                        if text.strip():
                            text_content.append(text)
                    except Exception as e:
                        logger.warning(f"Error extracting text from page {page_num}: {e}")

                full_text = "\n\n".join(text_content)

                # Extract metadata
                metadata = {
                    'file_name': file_path.name,
                    'file_path': str(file_path.absolute()),
                    'file_type': 'pdf',
                    'file_size': file_path.stat().st_size,
                    'num_pages': len(pdf_reader.pages),
                    'parsed_at': datetime.utcnow().isoformat(),
                    'char_count': len(full_text),
                    'word_count': len(full_text.split())
                }

                # Extract PDF metadata if available
                if pdf_reader.metadata:
                    pdf_meta = pdf_reader.metadata
                    metadata.update({
                        'title': pdf_meta.get('/Title', ''),
                        'author': pdf_meta.get('/Author', ''),
                        'subject': pdf_meta.get('/Subject', ''),
                        'creator': pdf_meta.get('/Creator', ''),
                        'producer': pdf_meta.get('/Producer', ''),
                        'creation_date': str(pdf_meta.get('/CreationDate', '')),
                        'modification_date': str(pdf_meta.get('/ModDate', ''))
                    })

                logger.info(f"Successfully parsed PDF: {file_path.name} ({metadata['num_pages']} pages)")

                return {
                    'text': full_text,
                    'metadata': metadata,
                    'success': True
                }

        except Exception as e:
            logger.error(f"Error parsing PDF {file_path}: {e}")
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
    parser = PDFParser()
    print("PDF Parser initialized successfully")

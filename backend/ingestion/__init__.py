"""
Document Ingestion Module
Handles parsing and metadata extraction for various document types
"""

from .pdf_parser import PDFParser
from .docx_parser import DOCXParser
from .txt_parser import TXTParser
from .html_parser import HTMLParser
from .email_parser import EmailParser
from .metadata_extractor import MetadataExtractor

__all__ = [
    'PDFParser',
    'DOCXParser',
    'TXTParser',
    'HTMLParser',
    'EmailParser',
    'MetadataExtractor'
]

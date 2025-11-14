"""
HTML Parser Module
Extracts text and metadata from HTML documents
"""

import logging
from pathlib import Path
from typing import Dict, Any
from datetime import datetime
from bs4 import BeautifulSoup
import chardet

logger = logging.getLogger(__name__)


class HTMLParser:
    """Parser for HTML documents"""

    def __init__(self):
        self.supported_extensions = ['.html', '.htm']

    def parse(self, file_path: str) -> Dict[str, Any]:
        """
        Parse an HTML file and extract text and metadata

        Args:
            file_path: Path to the HTML file

        Returns:
            Dictionary containing extracted text and metadata
        """
        try:
            file_path = Path(file_path)

            if not file_path.exists():
                raise FileNotFoundError(f"File not found: {file_path}")

            if file_path.suffix.lower() not in self.supported_extensions:
                raise ValueError(f"Unsupported file type: {file_path.suffix}")

            logger.info(f"Parsing HTML: {file_path}")

            # Detect encoding
            with open(file_path, 'rb') as file:
                raw_data = file.read()
                detected = chardet.detect(raw_data)
                encoding = detected['encoding'] or 'utf-8'

            # Read and parse HTML
            try:
                with open(file_path, 'r', encoding=encoding) as file:
                    html_content = file.read()
            except UnicodeDecodeError:
                with open(file_path, 'r', encoding='utf-8', errors='ignore') as file:
                    html_content = file.read()
                encoding = 'utf-8 (with errors ignored)'

            soup = BeautifulSoup(html_content, 'html.parser')

            # Remove script and style elements
            for script in soup(["script", "style"]):
                script.decompose()

            # Extract text
            text = soup.get_text(separator='\n', strip=True)

            # Clean up whitespace
            lines = [line.strip() for line in text.split('\n') if line.strip()]
            clean_text = '\n\n'.join(lines)

            # Extract metadata from HTML
            metadata = {
                'file_name': file_path.name,
                'file_path': str(file_path.absolute()),
                'file_type': 'html',
                'file_size': file_path.stat().st_size,
                'encoding': encoding,
                'parsed_at': datetime.utcnow().isoformat(),
                'char_count': len(clean_text),
                'word_count': len(clean_text.split())
            }

            # Extract HTML meta tags
            try:
                title_tag = soup.find('title')
                metadata['title'] = title_tag.string if title_tag else ''

                # Extract meta tags
                meta_tags = soup.find_all('meta')
                for meta in meta_tags:
                    name = meta.get('name', '').lower()
                    content = meta.get('content', '')

                    if name == 'description':
                        metadata['description'] = content
                    elif name == 'keywords':
                        metadata['keywords'] = content
                    elif name == 'author':
                        metadata['author'] = content
                    elif name == 'date':
                        metadata['date'] = content

                # Count common HTML elements
                metadata['num_paragraphs'] = len(soup.find_all('p'))
                metadata['num_headings'] = len(soup.find_all(['h1', 'h2', 'h3', 'h4', 'h5', 'h6']))
                metadata['num_links'] = len(soup.find_all('a'))
                metadata['num_images'] = len(soup.find_all('img'))
                metadata['num_tables'] = len(soup.find_all('table'))

            except Exception as e:
                logger.warning(f"Could not extract some HTML metadata: {e}")

            logger.info(f"Successfully parsed HTML: {file_path.name}")

            return {
                'text': clean_text,
                'metadata': metadata,
                'success': True
            }

        except Exception as e:
            logger.error(f"Error parsing HTML {file_path}: {e}")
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
    parser = HTMLParser()
    print("HTML Parser initialized successfully")

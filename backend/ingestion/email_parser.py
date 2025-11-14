"""
Email Parser Module
Extracts text and metadata from email files (.eml)
"""

import logging
from pathlib import Path
from typing import Dict, Any
from datetime import datetime
import email
from email import policy
from email.parser import BytesParser
import chardet

logger = logging.getLogger(__name__)


class EmailParser:
    """Parser for email documents (.eml)"""

    def __init__(self):
        self.supported_extensions = ['.eml']

    def parse(self, file_path: str) -> Dict[str, Any]:
        """
        Parse an email file and extract text and metadata

        Args:
            file_path: Path to the email file

        Returns:
            Dictionary containing extracted text and metadata
        """
        try:
            file_path = Path(file_path)

            if not file_path.exists():
                raise FileNotFoundError(f"File not found: {file_path}")

            if file_path.suffix.lower() not in self.supported_extensions:
                raise ValueError(f"Unsupported file type: {file_path.suffix}")

            logger.info(f"Parsing Email: {file_path}")

            # Read email file
            with open(file_path, 'rb') as file:
                msg = BytesParser(policy=policy.default).parse(file)

            # Extract text content
            text_parts = []

            # Get subject
            subject = msg.get('subject', '')
            if subject:
                text_parts.append(f"Subject: {subject}")

            # Get body
            body = ""
            if msg.is_multipart():
                for part in msg.walk():
                    content_type = part.get_content_type()
                    content_disposition = str(part.get("Content-Disposition", ""))

                    # Skip attachments
                    if "attachment" in content_disposition:
                        continue

                    # Extract text/plain parts
                    if content_type == "text/plain":
                        try:
                            payload = part.get_payload(decode=True)
                            if payload:
                                # Detect encoding
                                detected = chardet.detect(payload)
                                encoding = detected['encoding'] or 'utf-8'
                                text = payload.decode(encoding, errors='ignore')
                                text_parts.append(text)
                        except Exception as e:
                            logger.warning(f"Error decoding email part: {e}")

                    # Extract text/html parts if no plain text found
                    elif content_type == "text/html" and not body:
                        try:
                            payload = part.get_payload(decode=True)
                            if payload:
                                from bs4 import BeautifulSoup
                                detected = chardet.detect(payload)
                                encoding = detected['encoding'] or 'utf-8'
                                html = payload.decode(encoding, errors='ignore')
                                soup = BeautifulSoup(html, 'html.parser')
                                text = soup.get_text(separator='\n', strip=True)
                                text_parts.append(text)
                        except Exception as e:
                            logger.warning(f"Error parsing HTML email part: {e}")
            else:
                # Single part message
                try:
                    payload = msg.get_payload(decode=True)
                    if payload:
                        detected = chardet.detect(payload)
                        encoding = detected['encoding'] or 'utf-8'
                        body = payload.decode(encoding, errors='ignore')
                        text_parts.append(body)
                except Exception as e:
                    logger.warning(f"Error decoding email body: {e}")

            full_text = "\n\n".join(text_parts)

            # Extract metadata
            metadata = {
                'file_name': file_path.name,
                'file_path': str(file_path.absolute()),
                'file_type': 'email',
                'file_size': file_path.stat().st_size,
                'parsed_at': datetime.utcnow().isoformat(),
                'char_count': len(full_text),
                'word_count': len(full_text.split()),
                'subject': subject,
                'from': msg.get('from', ''),
                'to': msg.get('to', ''),
                'cc': msg.get('cc', ''),
                'date': msg.get('date', ''),
                'message_id': msg.get('message-id', '')
            }

            # Count attachments
            if msg.is_multipart():
                attachments = []
                for part in msg.walk():
                    content_disposition = str(part.get("Content-Disposition", ""))
                    if "attachment" in content_disposition:
                        filename = part.get_filename()
                        if filename:
                            attachments.append(filename)
                metadata['attachments'] = attachments
                metadata['num_attachments'] = len(attachments)

            logger.info(f"Successfully parsed Email: {file_path.name}")

            return {
                'text': full_text,
                'metadata': metadata,
                'success': True
            }

        except Exception as e:
            logger.error(f"Error parsing Email {file_path}: {e}")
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
    parser = EmailParser()
    print("Email Parser initialized successfully")

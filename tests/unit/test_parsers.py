"""
Unit tests for document parsers
"""

import unittest
import sys
from pathlib import Path
import tempfile
import os

# Add backend to path
sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from backend.ingestion.txt_parser import TXTParser
from backend.ingestion.metadata_extractor import MetadataExtractor


class TestTXTParser(unittest.TestCase):
    """Test cases for TXT Parser"""

    def setUp(self):
        """Set up test fixtures"""
        self.parser = TXTParser()
        self.temp_dir = tempfile.mkdtemp()

    def tearDown(self):
        """Clean up test files"""
        import shutil
        if os.path.exists(self.temp_dir):
            shutil.rmtree(self.temp_dir)

    def test_initialization(self):
        """Test parser initialization"""
        self.assertIsInstance(self.parser.supported_extensions, list)
        self.assertIn('.txt', self.parser.supported_extensions)

    def test_is_supported(self):
        """Test file type support check"""
        self.assertTrue(self.parser.is_supported('test.txt'))
        self.assertTrue(self.parser.is_supported('test.md'))
        self.assertFalse(self.parser.is_supported('test.pdf'))

    def test_parse_txt_file(self):
        """Test parsing a TXT file"""
        # Create a test file
        test_file = Path(self.temp_dir) / "test.txt"
        test_content = "This is a test file.\nIt has multiple lines.\nFor testing purposes."

        with open(test_file, 'w') as f:
            f.write(test_content)

        # Parse the file
        result = self.parser.parse(str(test_file))

        # Verify results
        self.assertTrue(result['success'])
        self.assertEqual(result['text'], test_content)
        self.assertIn('metadata', result)
        self.assertEqual(result['metadata']['file_name'], 'test.txt')
        self.assertEqual(result['metadata']['file_type'], 'txt')

    def test_parse_nonexistent_file(self):
        """Test parsing a non-existent file"""
        result = self.parser.parse('/nonexistent/file.txt')
        self.assertFalse(result['success'])
        self.assertIn('error', result)

    def test_parse_empty_file(self):
        """Test parsing an empty file"""
        test_file = Path(self.temp_dir) / "empty.txt"
        test_file.touch()

        result = self.parser.parse(str(test_file))
        self.assertTrue(result['success'])
        self.assertEqual(result['text'], '')


class TestMetadataExtractor(unittest.TestCase):
    """Test cases for Metadata Extractor"""

    def setUp(self):
        """Set up test fixtures"""
        self.extractor = MetadataExtractor()
        self.temp_dir = tempfile.mkdtemp()

    def tearDown(self):
        """Clean up test files"""
        import shutil
        if os.path.exists(self.temp_dir):
            shutil.rmtree(self.temp_dir)

    def test_initialization(self):
        """Test extractor initialization"""
        self.assertIn('txt', self.extractor.parsers)
        self.assertIn('pdf', self.extractor.parsers)
        self.assertIn('docx', self.extractor.parsers)

    def test_extract_txt(self):
        """Test extraction from TXT file"""
        test_file = Path(self.temp_dir) / "test.txt"
        test_content = "Test content for extraction."

        with open(test_file, 'w') as f:
            f.write(test_content)

        result = self.extractor.extract(str(test_file))

        self.assertTrue(result['success'])
        self.assertEqual(result['text'], test_content)

    def test_extract_batch(self):
        """Test batch extraction"""
        # Create multiple test files
        files = []
        for i in range(3):
            test_file = Path(self.temp_dir) / f"test{i}.txt"
            with open(test_file, 'w') as f:
                f.write(f"Content {i}")
            files.append(str(test_file))

        results = self.extractor.extract_batch(files)

        self.assertEqual(len(results), 3)
        for file_path in files:
            self.assertIn(file_path, results)
            self.assertTrue(results[file_path]['success'])


if __name__ == '__main__':
    unittest.main()

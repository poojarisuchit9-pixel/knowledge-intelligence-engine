#!/usr/bin/env python3
"""
Installation Verification Script
Tests that all components can be imported and initialized
"""

import sys
from pathlib import Path

def test_imports():
    """Test that all required modules can be imported"""
    print("Testing imports...")

    try:
        # Document parsing
        import PyPDF2
        print("✓ PyPDF2")

        from docx import Document
        print("✓ python-docx")

        from bs4 import BeautifulSoup
        print("✓ BeautifulSoup")

        import chardet
        print("✓ chardet")

        # Embeddings
        from sentence_transformers import SentenceTransformer
        print("✓ sentence-transformers")

        import faiss
        print("✓ faiss")

        import tiktoken
        print("✓ tiktoken")

        import numpy as np
        print("✓ numpy")

        # API
        from fastapi import FastAPI
        print("✓ fastapi")

        import uvicorn
        print("✓ uvicorn")

        # UI
        import streamlit
        print("✓ streamlit")

        print("\n✅ All imports successful!\n")
        return True

    except ImportError as e:
        print(f"\n❌ Import failed: {e}\n")
        return False


def test_backend_modules():
    """Test that backend modules can be imported"""
    print("Testing backend modules...")

    try:
        from backend.ingestion import MetadataExtractor
        print("✓ Ingestion module")

        from backend.embeddings import TextChunker, EmbeddingGenerator, VectorStore
        print("✓ Embeddings module")

        from backend.rag import Retriever, QAChain, Summarizer
        print("✓ RAG module")

        print("\n✅ All backend modules loaded!\n")
        return True

    except ImportError as e:
        print(f"\n❌ Backend import failed: {e}\n")
        return False


def test_basic_functionality():
    """Test basic functionality of core components"""
    print("Testing basic functionality...")

    try:
        # Test chunker
        from backend.embeddings import TextChunker
        chunker = TextChunker(chunk_size=100, chunk_overlap=20)
        test_text = "This is a test sentence. " * 50
        chunks = chunker.chunk_text(test_text)
        assert len(chunks) > 0, "Chunker produced no chunks"
        print(f"✓ Chunker created {len(chunks)} chunks")

        # Test parsers
        from backend.ingestion import TXTParser
        parser = TXTParser()
        assert parser.is_supported("test.txt"), "TXT parser doesn't support .txt"
        print("✓ TXT Parser")

        # Test metadata extractor
        from backend.ingestion import MetadataExtractor
        extractor = MetadataExtractor()
        assert 'txt' in extractor.parsers, "Metadata extractor missing txt parser"
        print("✓ Metadata Extractor")

        print("\n✅ Basic functionality tests passed!\n")
        return True

    except Exception as e:
        print(f"\n❌ Functionality test failed: {e}\n")
        import traceback
        traceback.print_exc()
        return False


def test_sample_documents():
    """Test that sample documents exist"""
    print("Testing sample documents...")

    sample_dir = Path("sample_docs")

    if not sample_dir.exists():
        print("❌ sample_docs directory not found")
        return False

    samples = list(sample_dir.glob("*.txt"))

    if len(samples) == 0:
        print("❌ No sample documents found")
        return False

    for sample in samples:
        print(f"✓ Found: {sample.name}")

    print(f"\n✅ Found {len(samples)} sample documents!\n")
    return True


def main():
    """Run all verification tests"""
    print("="*60)
    print("Knowledge Intelligence Engine - Installation Verification")
    print("="*60)
    print()

    results = []

    # Run tests
    results.append(("Imports", test_imports()))
    results.append(("Backend Modules", test_backend_modules()))
    results.append(("Basic Functionality", test_basic_functionality()))
    results.append(("Sample Documents", test_sample_documents()))

    # Summary
    print("="*60)
    print("VERIFICATION SUMMARY")
    print("="*60)

    all_passed = True
    for name, passed in results:
        status = "✅ PASSED" if passed else "❌ FAILED"
        print(f"{name}: {status}")
        if not passed:
            all_passed = False

    print("="*60)

    if all_passed:
        print("\n🎉 All verification tests passed!")
        print("\nYou can now:")
        print("  1. Start the API: ./start_api.sh")
        print("  2. Start the UI: ./start_ui.sh")
        print("  3. Access the UI at: http://localhost:8501")
        return 0
    else:
        print("\n⚠️  Some tests failed. Please check the errors above.")
        return 1


if __name__ == "__main__":
    sys.exit(main())

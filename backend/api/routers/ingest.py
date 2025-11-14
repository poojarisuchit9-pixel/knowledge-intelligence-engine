"""
Document Ingestion Router
Handles document upload and processing
"""

import logging
from pathlib import Path
from typing import List
import shutil
from datetime import datetime

from fastapi import APIRouter, UploadFile, File, HTTPException, BackgroundTasks
from pydantic import BaseModel

from ...ingestion import MetadataExtractor
from ...embeddings import TextChunker

logger = logging.getLogger(__name__)

router = APIRouter()


class IngestResponse(BaseModel):
    """Response model for ingestion"""
    success: bool
    message: str
    files_processed: int
    chunks_created: int
    file_details: List[dict]


class IngestStatus(BaseModel):
    """Status model for ingestion"""
    status: str
    message: str


def process_document(
    file_path: Path,
    app_state: dict
) -> dict:
    """
    Process a single document

    Args:
        file_path: Path to the document
        app_state: Application state

    Returns:
        Dictionary with processing results
    """
    try:
        # Extract text and metadata
        extractor = MetadataExtractor()
        extraction_result = extractor.extract(str(file_path))

        if not extraction_result['success']:
            return {
                'file_name': file_path.name,
                'success': False,
                'error': extraction_result.get('error', 'Unknown error')
            }

        text = extraction_result['text']
        metadata = extraction_result['metadata']

        # Chunk the text
        chunker = TextChunker(chunk_size=800, chunk_overlap=100)
        chunks = chunker.chunk_text(text, metadata)

        if not chunks:
            return {
                'file_name': file_path.name,
                'success': False,
                'error': 'No chunks created (empty document?)'
            }

        # Generate embeddings
        embedding_generator = app_state['embedding_generator']
        enriched_chunks = embedding_generator.generate_embeddings_for_chunks(chunks)

        # Add to vector store
        embeddings = [chunk['embedding'] for chunk in enriched_chunks]
        chunk_metadata = [chunk['metadata'] for chunk in enriched_chunks]

        # Add text to metadata for retrieval
        for i, chunk in enumerate(enriched_chunks):
            chunk_metadata[i]['text'] = chunk['text']

        vector_store = app_state['vector_store']
        vector_store.add_embeddings(embeddings, chunk_metadata)

        # Save processed document metadata
        processed_dir = app_state['base_dir'] / 'data' / 'processed'
        processed_dir.mkdir(parents=True, exist_ok=True)

        metadata_file = processed_dir / f"{file_path.stem}_metadata.json"
        extractor.save_metadata(metadata, str(metadata_file))

        logger.info(f"Successfully processed {file_path.name}: {len(chunks)} chunks")

        return {
            'file_name': file_path.name,
            'success': True,
            'num_chunks': len(chunks),
            'metadata': metadata
        }

    except Exception as e:
        logger.error(f"Error processing {file_path.name}: {e}")
        return {
            'file_name': file_path.name,
            'success': False,
            'error': str(e)
        }


async def process_documents_background(
    file_paths: List[Path],
    app_state: dict
):
    """Process documents in background"""
    for file_path in file_paths:
        try:
            process_document(file_path, app_state)
        except Exception as e:
            logger.error(f"Error in background processing of {file_path}: {e}")

    # Save vector store after all processing
    try:
        app_state['vector_store'].save(str(app_state['vectorstore_dir']))
        logger.info("Saved vector store after ingestion")
    except Exception as e:
        logger.error(f"Error saving vector store: {e}")


@router.post("/ingest", response_model=IngestResponse)
async def ingest_documents(
    background_tasks: BackgroundTasks,
    files: List[UploadFile] = File(...)
):
    """
    Upload and ingest documents

    Args:
        files: List of files to upload

    Returns:
        Ingestion results
    """
    try:
        from ..main import get_app_state
        app_state = get_app_state()

        if not files:
            raise HTTPException(status_code=400, detail="No files provided")

        # Create upload directory
        upload_dir = app_state['base_dir'] / 'data' / 'uploads'
        upload_dir.mkdir(parents=True, exist_ok=True)

        # Save uploaded files
        saved_files = []
        for file in files:
            try:
                # Check file size (max 25MB)
                file.file.seek(0, 2)
                file_size = file.file.tell()
                file.file.seek(0)

                if file_size > 25 * 1024 * 1024:  # 25MB
                    logger.warning(f"File {file.filename} too large ({file_size} bytes)")
                    continue

                # Save file
                timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
                file_path = upload_dir / f"{timestamp}_{file.filename}"

                with open(file_path, "wb") as buffer:
                    shutil.copyfileobj(file.file, buffer)

                saved_files.append(file_path)
                logger.info(f"Saved uploaded file: {file.filename}")

            except Exception as e:
                logger.error(f"Error saving file {file.filename}: {e}")

        if not saved_files:
            raise HTTPException(status_code=400, detail="No files could be saved")

        # Process documents
        file_details = []
        total_chunks = 0

        for file_path in saved_files:
            result = process_document(file_path, app_state)
            file_details.append(result)

            if result['success']:
                total_chunks += result.get('num_chunks', 0)

        # Save vector store
        app_state['vector_store'].save(str(app_state['vectorstore_dir']))

        successful = sum(1 for f in file_details if f['success'])

        return IngestResponse(
            success=True,
            message=f"Processed {successful} of {len(saved_files)} files",
            files_processed=successful,
            chunks_created=total_chunks,
            file_details=file_details
        )

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error in ingestion endpoint: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/ingest/status", response_model=IngestStatus)
async def get_ingest_status():
    """Get ingestion status"""
    try:
        from ..main import get_app_state
        app_state = get_app_state()

        stats = app_state['vector_store'].get_stats()

        return IngestStatus(
            status="ready",
            message=f"Vector store has {stats['total_vectors']} vectors"
        )

    except Exception as e:
        logger.error(f"Error getting ingest status: {e}")
        raise HTTPException(status_code=500, detail=str(e))

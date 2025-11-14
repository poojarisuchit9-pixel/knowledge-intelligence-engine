"""
FastAPI Main Application
Knowledge Intelligence Engine API
"""

import logging
from pathlib import Path
from contextlib import asynccontextmanager

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from .routers import ingest, search, chat
from ..embeddings import EmbeddingGenerator, VectorStore
from ..rag import Retriever, QAChain, Summarizer

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Global state
app_state = {}


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Startup and shutdown events"""
    # Startup
    logger.info("Starting Knowledge Intelligence Engine API...")

    try:
        # Initialize paths
        base_dir = Path(__file__).parent.parent.parent
        vectorstore_dir = base_dir / "embeddings" / "vectorstore"
        vectorstore_dir.mkdir(parents=True, exist_ok=True)

        # Initialize embedding generator
        logger.info("Initializing embedding generator...")
        embedding_generator = EmbeddingGenerator(
            model_name="sentence-transformers/all-MiniLM-L6-v2"
        )

        # Initialize vector store
        logger.info("Initializing vector store...")
        vector_store = VectorStore(
            embedding_dim=embedding_generator.get_embedding_dimension()
        )

        # Try to load existing vector store
        try:
            vector_store.load(str(vectorstore_dir))
            logger.info(f"Loaded existing vector store with {vector_store.get_stats()['total_vectors']} vectors")
        except Exception as e:
            logger.warning(f"No existing vector store found or error loading: {e}")
            logger.info("Starting with empty vector store")

        # Initialize retriever
        logger.info("Initializing retriever...")
        retriever = Retriever(
            vector_store=vector_store,
            embedding_generator=embedding_generator,
            top_k=5
        )

        # Initialize QA chain
        logger.info("Initializing QA chain...")
        qa_chain = QAChain(
            retriever=retriever,
            model_name="deepset/roberta-base-squad2"
        )

        # Initialize summarizer
        logger.info("Initializing summarizer...")
        summarizer = Summarizer(
            model_name="facebook/bart-large-cnn"
        )

        # Store in app state
        app_state["embedding_generator"] = embedding_generator
        app_state["vector_store"] = vector_store
        app_state["retriever"] = retriever
        app_state["qa_chain"] = qa_chain
        app_state["summarizer"] = summarizer
        app_state["vectorstore_dir"] = vectorstore_dir
        app_state["base_dir"] = base_dir

        logger.info("API startup complete!")

    except Exception as e:
        logger.error(f"Error during startup: {e}")
        raise

    yield

    # Shutdown
    logger.info("Shutting down API...")

    # Save vector store
    try:
        if "vector_store" in app_state and "vectorstore_dir" in app_state:
            app_state["vector_store"].save(str(app_state["vectorstore_dir"]))
            logger.info("Saved vector store")
    except Exception as e:
        logger.error(f"Error saving vector store: {e}")

    logger.info("API shutdown complete")


# Create FastAPI app
app = FastAPI(
    title="Knowledge Intelligence Engine API",
    description="Internal document search, Q&A, and summarization API",
    version="1.0.0",
    lifespan=lifespan
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, restrict this
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# Health check endpoint
@app.get("/health", tags=["Health"])
async def health_check():
    """Check API health status"""
    try:
        stats = app_state.get("vector_store", {})
        if hasattr(stats, 'get_stats'):
            stats = stats.get_stats()
        else:
            stats = {}

        return {
            "status": "healthy",
            "vectorstore_stats": stats
        }
    except Exception as e:
        logger.error(f"Health check error: {e}")
        return JSONResponse(
            status_code=500,
            content={"status": "unhealthy", "error": str(e)}
        )


@app.get("/", tags=["Root"])
async def root():
    """API root endpoint"""
    return {
        "message": "Knowledge Intelligence Engine API",
        "version": "1.0.0",
        "endpoints": {
            "health": "/health",
            "docs": "/docs",
            "ingest": "/ingest",
            "search": "/search",
            "query": "/query",
            "summarize": "/summarize"
        }
    }


# Include routers
app.include_router(ingest.router, prefix="/api", tags=["Ingest"])
app.include_router(search.router, prefix="/api", tags=["Search"])
app.include_router(chat.router, prefix="/api", tags=["Chat"])


# Make app_state accessible to routers
def get_app_state():
    """Get application state"""
    return app_state


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8000,
        reload=True
    )

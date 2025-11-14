# System Architecture

## Overview

The Knowledge Intelligence Engine is a modular, production-ready system for document intelligence. It follows a layered architecture pattern with clear separation of concerns.

## Architecture Layers

### 1. Presentation Layer

#### Streamlit UI (`ui/app.py`)
- **Purpose**: User-friendly web interface
- **Features**:
  - Document upload interface
  - Search interface
  - Q&A chat interface
  - Summarization interface
- **Technology**: Streamlit
- **Communication**: HTTP REST calls to FastAPI backend

#### REST API (`backend/api/`)
- **Purpose**: Programmatic access to all functionality
- **Framework**: FastAPI
- **Features**:
  - OpenAPI/Swagger documentation
  - Request validation
  - Async support
  - CORS middleware

### 2. Application Layer

#### API Routers (`backend/api/routers/`)

**Ingest Router** (`ingest.py`)
- Document upload handling
- File validation
- Processing orchestration
- Background task management

**Search Router** (`search.py`)
- Semantic search endpoint
- Summarization endpoint
- Result formatting

**Chat Router** (`chat.py`)
- Question answering endpoint
- Batch query support
- Source attribution

### 3. Business Logic Layer

#### Document Ingestion (`backend/ingestion/`)

**Parser Modules**:
- `pdf_parser.py`: PDF document parsing
- `docx_parser.py`: Microsoft Word document parsing
- `txt_parser.py`: Plain text and markdown parsing
- `html_parser.py`: HTML document parsing
- `email_parser.py`: Email (.eml) parsing

**Metadata Extractor** (`metadata_extractor.py`):
- Orchestrates parsing across file types
- Extracts document metadata
- Handles batch processing

#### Embeddings Generation (`backend/embeddings/`)

**Text Chunker** (`chunker.py`):
- Splits documents into retrievable chunks
- Configurable chunk size and overlap
- Token-aware chunking
- Preserves context with overlap

**Embedding Generator** (`build_embeddings.py`):
- Uses Sentence Transformers
- Batch processing for efficiency
- GPU support (when available)
- Caching and optimization

**Vector Store** (`vector_store.py`):
- FAISS-based vector database
- Efficient similarity search
- Persistent storage
- Metadata management

#### RAG Pipeline (`backend/rag/`)

**Retriever** (`retriever.py`):
- Semantic search over embeddings
- Ranking and scoring
- Context preparation for LLMs
- Configurable top-k retrieval

**QA Chain** (`qa_chain.py`):
- Question answering using transformers
- Context-aware responses
- Confidence scoring
- Source attribution

**Summarizer** (`summarizer.py`):
- Document and context summarization
- Configurable summary length
- Extractive and abstractive methods
- Multi-document summarization

### 4. Data Layer

#### Document Storage
- **Location**: `data/uploads/`
- **Format**: Original file formats
- **Organization**: Timestamped filenames

#### Metadata Storage
- **Location**: `data/processed/`
- **Format**: JSON files
- **Content**: Extracted metadata per document

#### Vector Store
- **Location**: `embeddings/vectorstore/`
- **Format**: FAISS index + pickle metadata
- **Components**:
  - `faiss_index.bin`: Vector index
  - `metadata.pkl`: Associated metadata
  - `config.json`: Store configuration

## Data Flow

### Document Ingestion Flow

```
User Upload → API Router → File Validation → Parser Selection
                                                    ↓
Metadata Storage ← Metadata Extraction ← Document Parsing
                                                    ↓
                                          Text Extraction
                                                    ↓
                                          Text Chunking
                                                    ↓
                                     Embedding Generation
                                                    ↓
                                      Vector Store Update
                                                    ↓
                                      Response to User
```

### Search Query Flow

```
User Query → API Router → Embedding Generation
                                    ↓
                          Vector Similarity Search
                                    ↓
                          Retrieve Top-K Chunks
                                    ↓
                          Rank and Format Results
                                    ↓
                          Response to User
```

### Question Answering Flow

```
User Question → API Router → Embedding Generation
                                        ↓
                              Retrieve Relevant Chunks
                                        ↓
                              Build Context Window
                                        ↓
                              QA Model Inference
                                        ↓
                              Extract Answer + Confidence
                                        ↓
                              Format with Sources
                                        ↓
                              Response to User
```

### Summarization Flow

```
User Query → API Router → Retrieve Relevant Documents
                                        ↓
                              Aggregate Context
                                        ↓
                              Summarization Model
                                        ↓
                              Generate Summary
                                        ↓
                              Attach Source References
                                        ↓
                              Response to User
```

## Component Interactions

```
┌─────────────────────────────────────────────────────────┐
│                    PRESENTATION                         │
│  ┌──────────────┐              ┌──────────────┐        │
│  │ Streamlit UI │─────────────▶│  FastAPI     │        │
│  └──────────────┘              └──────┬───────┘        │
└────────────────────────────────────────┼────────────────┘
                                         │
┌────────────────────────────────────────┼────────────────┐
│                   APPLICATION          │                │
│  ┌──────────────┐  ┌──────────────┐  ┌┴─────────────┐  │
│  │Ingest Router │  │Search Router │  │ Chat Router  │  │
│  └──────┬───────┘  └──────┬───────┘  └──────┬───────┘  │
└─────────┼──────────────────┼──────────────────┼─────────┘
          │                  │                  │
┌─────────┼──────────────────┼──────────────────┼─────────┐
│    BUSINESS LOGIC          │                  │         │
│  ┌─────▼────────┐  ┌───────▼────────┐  ┌─────▼──────┐  │
│  │  Ingestion   │  │   Embeddings   │  │    RAG     │  │
│  │   Pipeline   │  │    Pipeline    │  │  Pipeline  │  │
│  └──────────────┘  └────────────────┘  └────────────┘  │
└─────────┬──────────────────┬──────────────────┬─────────┘
          │                  │                  │
┌─────────▼──────────────────▼──────────────────▼─────────┐
│                      DATA LAYER                          │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐  │
│  │   Files      │  │Vector Store  │  │  Metadata    │  │
│  └──────────────┘  └──────────────┘  └──────────────┘  │
└──────────────────────────────────────────────────────────┘
```

## Technology Decisions

### Why Sentence Transformers?
- Efficient embedding generation
- Pre-trained models available
- Good balance of quality and speed
- No API costs
- Runs locally

### Why FAISS?
- Industry-standard for vector search
- Highly optimized (C++)
- Supports billions of vectors
- Multiple index types
- Facebook's proven solution

### Why FastAPI?
- High performance (async)
- Automatic API documentation
- Type hints and validation
- Modern Python features
- Production-ready

### Why Streamlit?
- Rapid UI development
- Python-native
- Good for internal tools
- Easy to customize
- No frontend expertise needed

## Scalability Considerations

### Current Limitations
- Single-server deployment
- In-memory vector store
- Synchronous processing
- No distributed storage

### Scaling Strategies

**Horizontal Scaling**:
- Add load balancer
- Multiple API instances
- Shared vector store
- Distributed task queue

**Vertical Scaling**:
- Increase server resources
- GPU for embeddings
- SSD for faster I/O
- More RAM for larger indexes

**Data Scaling**:
- Partition vector store
- Implement sharding
- Use distributed FAISS
- Compress embeddings

**Processing Scaling**:
- Async document processing
- Task queue (Celery/RQ)
- Batch processing
- Streaming responses

## Security Architecture

### Current Implementation
- Local file storage
- No authentication
- No encryption at rest
- CORS enabled (development)

### Production Recommendations
- Add authentication (JWT/OAuth2)
- Implement RBAC
- Encrypt documents at rest
- Use HTTPS/TLS
- API rate limiting
- Input sanitization
- Audit logging
- Secrets management

## Monitoring and Observability

### Recommended Additions
- Prometheus metrics
- ELK stack for logs
- Distributed tracing
- Health checks
- Performance metrics
- Error tracking
- Usage analytics

## Deployment Architecture

### Development
```
┌──────────────┐
│   Laptop     │
│ ┌──────────┐ │
│ │ API:8000 │ │
│ └──────────┘ │
│ ┌──────────┐ │
│ │ UI:8501  │ │
│ └──────────┘ │
└──────────────┘
```

### Production (Recommended)
```
┌─────────────────────────────────────────────┐
│             Load Balancer (Nginx)           │
└─────────────┬───────────────────────────────┘
              │
    ┌─────────┴─────────┐
    │                   │
┌───▼────┐         ┌────▼───┐
│ API 1  │         │ API 2  │
│ Worker │         │ Worker │
└───┬────┘         └────┬───┘
    │                   │
    └─────────┬─────────┘
              │
    ┌─────────▼─────────┐
    │                   │
┌───▼────────┐    ┌─────▼──────┐
│Vector Store│    │  Document  │
│  (Shared)  │    │   Storage  │
└────────────┘    └────────────┘
```

## Extension Points

### Adding New Document Types
1. Create parser in `backend/ingestion/`
2. Implement `parse()` method
3. Register in `metadata_extractor.py`

### Adding New Endpoints
1. Create router in `backend/api/routers/`
2. Define Pydantic models
3. Implement endpoint logic
4. Register in `main.py`

### Custom Embedding Models
1. Modify `EmbeddingGenerator` initialization
2. Ensure compatible dimension
3. Update vector store

### Alternative Vector Stores
1. Implement `VectorStore` interface
2. Add save/load methods
3. Maintain API compatibility

## Performance Optimization

### Embedding Generation
- Batch processing
- GPU acceleration
- Model quantization
- Caching frequent queries

### Vector Search
- Index optimization
- Approximate search (IVF)
- Dimension reduction
- Query optimization

### API Performance
- Response caching
- Connection pooling
- Async processing
- Request batching

## Testing Strategy

### Unit Tests
- Individual component testing
- Mock external dependencies
- High code coverage

### Integration Tests
- End-to-end workflows
- API endpoint testing
- Database interactions

### Performance Tests
- Load testing
- Stress testing
- Benchmark comparisons

### Validation Tests
- Result quality
- Accuracy metrics
- User acceptance

## Future Architecture Considerations

### Potential Enhancements
- GraphQL API
- WebSocket for real-time
- Microservices architecture
- Event-driven processing
- Multi-tenant support
- Federated search
- Active learning pipeline
- A/B testing framework

### Technology Alternatives
- **Vector DB**: Pinecone, Weaviate, Milvus
- **LLM**: Local LLaMA, GPT-4, Claude
- **Storage**: S3, PostgreSQL, MongoDB
- **Queue**: RabbitMQ, Kafka, Redis
- **Cache**: Redis, Memcached
- **Search**: Elasticsearch

---

This architecture provides a solid foundation that can evolve with organizational needs while maintaining modularity and maintainability.

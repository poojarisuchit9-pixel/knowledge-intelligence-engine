# Quick Start Guide

Get up and running with the Knowledge Intelligence Engine in 5 minutes!

## Prerequisites

- Python 3.10+ installed
- 4GB+ RAM available
- Internet connection (for downloading models on first run)

## Installation (3 steps)

### Step 1: Install Dependencies

```bash
pip install -r requirements.txt
```

This will install all required packages. First run may take 5-10 minutes.

### Step 2: Verify Installation

```bash
python verify_installation.py
```

You should see all checks pass with ✅ marks.

### Step 3: Start the System

**Terminal 1 - Start API:**
```bash
./start_api.sh
```

Wait for: "Application startup complete"

**Terminal 2 - Start UI:**
```bash
./start_ui.sh
```

Wait for: "You can now view your Streamlit app"

## First Use

### 1. Access the UI

Open your browser to: http://localhost:8501

### 2. Upload Sample Documents

- Click the "Upload" tab
- Click "Browse files"
- Navigate to `sample_docs/`
- Select all 3 sample documents
- Click "Upload and Process"
- Wait for processing (20-30 seconds)

### 3. Try Semantic Search

- Go to "Search" tab
- Enter: "What is machine learning?"
- View results

### 4. Ask Questions

- Go to "Q&A" tab
- Enter: "What are the types of machine learning?"
- Get AI-generated answer with sources

### 5. Generate Summaries

- Go to "Summarize" tab
- Enter: "machine learning"
- Get summary of relevant documents

## API Access

The API is also available at: http://localhost:8000

### Try it with curl:

**Health Check:**
```bash
curl http://localhost:8000/health
```

**Search:**
```bash
curl "http://localhost:8000/api/search?q=remote%20work&top_k=3"
```

**Ask Question:**
```bash
curl -X POST http://localhost:8000/api/query \
  -H "Content-Type: application/json" \
  -d '{"question": "What is the remote work policy?"}'
```

## API Documentation

Interactive API docs: http://localhost:8000/docs

## Troubleshooting

### "Port 8000 already in use"

```bash
lsof -ti:8000 | xargs kill -9
./start_api.sh
```

### "Module not found"

```bash
pip install -r requirements.txt --force-reinstall
```

### "Models downloading"

First run downloads ~2GB of models. This is normal and only happens once.

### "Out of memory"

Close other applications or upgrade RAM to 8GB+.

## Next Steps

- Read the full [README.md](README.md)
- Check the [ARCHITECTURE.md](ARCHITECTURE.md)
- Upload your own documents
- Integrate with your applications via API
- Customize models and settings

## Common Use Cases

### 1. Company Policy Search
Upload HR documents, policies, and procedures. Ask questions like:
- "What is the vacation policy?"
- "How do I request time off?"
- "What are the remote work guidelines?"

### 2. Technical Documentation
Upload technical docs, API references, guides. Ask:
- "How do I configure the API?"
- "What are the system requirements?"
- "How do I troubleshoot errors?"

### 3. Meeting Notes & Reports
Upload meeting minutes, reports, memos. Ask:
- "What were the Q4 goals?"
- "What action items were assigned?"
- "Summarize the planning meeting"

### 4. Research & Analysis
Upload research papers, articles, studies. Ask:
- "What are the main findings?"
- "Compare the methodologies"
- "Summarize the conclusions"

## Tips for Best Results

1. **Upload Quality Documents**: Clean, well-formatted documents work best
2. **Use Specific Queries**: More specific questions get better answers
3. **Check Sources**: Always review the source documents provided
4. **Batch Upload**: Upload related documents together for better context
5. **Regular Updates**: Re-upload updated versions of documents as needed

## Getting Help

- Check the [README.md](README.md) for detailed documentation
- Review [ARCHITECTURE.md](ARCHITECTURE.md) for system design
- Open an issue on GitHub for bugs or questions

## What's Next?

- Explore the full API capabilities
- Customize embedding models
- Add your own document parsers
- Integrate with your existing systems
- Deploy to production

Happy querying! 🚀

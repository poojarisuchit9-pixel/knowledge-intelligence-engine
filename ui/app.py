"""
Streamlit UI for Knowledge Intelligence Engine
Interactive web interface for document management and querying
"""

import streamlit as st
import requests
import json
from pathlib import Path
from typing import List, Optional
import time

# Configuration
API_BASE_URL = "http://localhost:8000/api"

# Page config
st.set_page_config(
    page_title="Knowledge Intelligence Engine",
    page_icon="📚",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS
st.markdown("""
<style>
    .main-header {
        font-size: 2.5rem;
        font-weight: bold;
        color: #1f77b4;
        text-align: center;
        padding: 1rem 0;
    }
    .sub-header {
        font-size: 1.2rem;
        color: #666;
        text-align: center;
        padding-bottom: 2rem;
    }
    .result-box {
        background-color: #f0f2f6;
        padding: 1rem;
        border-radius: 0.5rem;
        margin: 0.5rem 0;
    }
    .source-box {
        background-color: #e8eaf0;
        padding: 0.5rem;
        border-radius: 0.3rem;
        margin: 0.3rem 0;
        font-size: 0.9rem;
    }
    .metric-card {
        background-color: #ffffff;
        padding: 1rem;
        border-radius: 0.5rem;
        box-shadow: 0 2px 4px rgba(0,0,0,0.1);
    }
</style>
""", unsafe_allow_html=True)


def check_api_health() -> bool:
    """Check if API is running"""
    try:
        response = requests.get("http://localhost:8000/health", timeout=2)
        return response.status_code == 200
    except:
        return False


def upload_documents(files: List) -> dict:
    """Upload documents to the API"""
    try:
        files_data = [
            ("files", (file.name, file, file.type))
            for file in files
        ]

        response = requests.post(
            f"{API_BASE_URL}/ingest",
            files=files_data,
            timeout=300  # 5 minutes for large files
        )

        if response.status_code == 200:
            return response.json()
        else:
            return {"success": False, "error": response.text}

    except Exception as e:
        return {"success": False, "error": str(e)}


def search_documents(query: str, top_k: int = 5) -> dict:
    """Search documents"""
    try:
        response = requests.get(
            f"{API_BASE_URL}/search",
            params={"q": query, "top_k": top_k},
            timeout=30
        )

        if response.status_code == 200:
            return response.json()
        else:
            return {"error": response.text}

    except Exception as e:
        return {"error": str(e)}


def ask_question(question: str, top_k: int = 5) -> dict:
    """Ask a question"""
    try:
        response = requests.post(
            f"{API_BASE_URL}/query",
            json={"question": question, "top_k": top_k, "return_sources": True},
            timeout=60
        )

        if response.status_code == 200:
            return response.json()
        else:
            return {"error": response.text}

    except Exception as e:
        return {"error": str(e)}


def summarize_query(query: str, max_length: int = 150) -> dict:
    """Summarize documents matching a query"""
    try:
        response = requests.post(
            f"{API_BASE_URL}/summarize",
            json={"query": query, "max_length": max_length},
            timeout=60
        )

        if response.status_code == 200:
            return response.json()
        else:
            return {"error": response.text}

    except Exception as e:
        return {"error": str(e)}


def get_vectorstore_stats() -> dict:
    """Get vector store statistics"""
    try:
        response = requests.get("http://localhost:8000/health", timeout=5)
        if response.status_code == 200:
            data = response.json()
            return data.get("vectorstore_stats", {})
        return {}
    except:
        return {}


# Main app
def main():
    # Header
    st.markdown('<div class="main-header">📚 Knowledge Intelligence Engine</div>', unsafe_allow_html=True)
    st.markdown('<div class="sub-header">Internal Document Search, Q&A, and Summarization</div>', unsafe_allow_html=True)

    # Check API health
    api_healthy = check_api_health()

    if not api_healthy:
        st.error("⚠️ API is not running! Please start the API server first.")
        st.code("python -m uvicorn backend.api.main:app --reload", language="bash")
        return

    st.success("✅ API is running")

    # Sidebar
    with st.sidebar:
        st.header("⚙️ Settings")

        # Get stats
        stats = get_vectorstore_stats()

        st.markdown("### 📊 Vector Store Stats")
        col1, col2 = st.columns(2)
        with col1:
            st.metric("Total Vectors", stats.get("total_vectors", 0))
        with col2:
            st.metric("Dimension", stats.get("embedding_dim", 0))

        st.markdown("---")

        # Search settings
        st.markdown("### 🔍 Search Settings")
        top_k = st.slider("Number of results", 1, 20, 5)

        st.markdown("---")

        # About
        st.markdown("### ℹ️ About")
        st.info("""
        This Knowledge Intelligence Engine allows you to:
        - Upload internal documents
        - Perform semantic search
        - Ask questions over documents
        - Generate summaries
        """)

    # Main content tabs
    tab1, tab2, tab3, tab4 = st.tabs(["📤 Upload", "🔍 Search", "💬 Q&A", "📝 Summarize"])

    # Tab 1: Upload Documents
    with tab1:
        st.header("Upload Documents")
        st.markdown("Upload PDF, DOCX, TXT, HTML, or EML files to add them to the knowledge base.")

        uploaded_files = st.file_uploader(
            "Choose files",
            type=["pdf", "docx", "txt", "html", "htm", "eml", "md"],
            accept_multiple_files=True
        )

        if uploaded_files:
            st.write(f"Selected {len(uploaded_files)} file(s)")

            for file in uploaded_files:
                st.write(f"- {file.name} ({file.size} bytes)")

            if st.button("Upload and Process", type="primary"):
                with st.spinner("Processing documents..."):
                    result = upload_documents(uploaded_files)

                if result.get("success"):
                    st.success(f"✅ {result['message']}")

                    col1, col2 = st.columns(2)
                    with col1:
                        st.metric("Files Processed", result["files_processed"])
                    with col2:
                        st.metric("Chunks Created", result["chunks_created"])

                    # Show file details
                    st.markdown("### File Details")
                    for detail in result.get("file_details", []):
                        if detail.get("success"):
                            st.success(f"✅ {detail['file_name']}: {detail.get('num_chunks', 0)} chunks")
                        else:
                            st.error(f"❌ {detail['file_name']}: {detail.get('error', 'Unknown error')}")

                else:
                    st.error(f"❌ Error: {result.get('error', 'Unknown error')}")

    # Tab 2: Search
    with tab2:
        st.header("Semantic Search")
        st.markdown("Search for relevant documents using natural language queries.")

        search_query = st.text_input("Enter your search query:", placeholder="e.g., machine learning algorithms")

        if st.button("Search", type="primary") or search_query:
            if search_query:
                with st.spinner("Searching..."):
                    results = search_documents(search_query, top_k)

                if "error" in results:
                    st.error(f"❌ Error: {results['error']}")
                else:
                    st.success(f"✅ Found {results['num_results']} results")

                    for result in results.get("results", []):
                        with st.expander(f"#{result['rank']} - Score: {result['score']:.4f}"):
                            st.markdown(f"**Text:**")
                            st.write(result["text"][:500] + "..." if len(result["text"]) > 500 else result["text"])

                            st.markdown(f"**Metadata:**")
                            metadata = result.get("metadata", {})
                            st.json({
                                k: v for k, v in metadata.items()
                                if k in ["file_name", "chunk_index", "word_count"]
                            })
            else:
                st.warning("Please enter a search query")

    # Tab 3: Q&A
    with tab3:
        st.header("Question Answering")
        st.markdown("Ask questions about your documents and get AI-powered answers.")

        question = st.text_area("Enter your question:", placeholder="e.g., What are the main findings in the research papers?")

        if st.button("Ask", type="primary") or question:
            if question:
                with st.spinner("Generating answer..."):
                    result = ask_question(question, top_k)

                if "error" in result:
                    st.error(f"❌ Error: {result['error']}")
                else:
                    # Display answer
                    st.markdown("### 💡 Answer")
                    st.markdown(f'<div class="result-box">{result["answer"]}</div>', unsafe_allow_html=True)

                    # Display confidence
                    confidence = result.get("confidence", 0)
                    st.progress(confidence)
                    st.caption(f"Confidence: {confidence:.2%}")

                    # Display sources
                    if result.get("sources"):
                        st.markdown("### 📚 Sources")
                        for i, source in enumerate(result["sources"][:3]):  # Show top 3 sources
                            with st.expander(f"Source {i+1} (Score: {source['score']:.4f})"):
                                st.write(source["text"][:300] + "..." if len(source["text"]) > 300 else source["text"])
            else:
                st.warning("Please enter a question")

    # Tab 4: Summarize
    with tab4:
        st.header("Document Summarization")
        st.markdown("Generate summaries of documents matching your query.")

        summary_query = st.text_input("Enter topic or query:", placeholder="e.g., quarterly sales report")
        max_length = st.slider("Summary length", 50, 300, 150)

        if st.button("Generate Summary", type="primary") or summary_query:
            if summary_query:
                with st.spinner("Generating summary..."):
                    result = summarize_query(summary_query, max_length)

                if "error" in result:
                    st.error(f"❌ Error: {result['error']}")
                else:
                    # Display summary
                    st.markdown("### 📝 Summary")
                    st.markdown(f'<div class="result-box">{result["summary"]}</div>', unsafe_allow_html=True)

                    st.caption(f"Based on {result.get('num_sources', 0)} source(s)")

                    # Display sources
                    if result.get("sources"):
                        st.markdown("### 📚 Sources Used")
                        for source in result["sources"][:5]:
                            st.markdown(f'<div class="source-box">• {source.get("metadata", {}).get("file_name", "Unknown")}</div>', unsafe_allow_html=True)
            else:
                st.warning("Please enter a query")


if __name__ == "__main__":
    main()

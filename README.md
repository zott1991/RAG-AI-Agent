# RAG AI Agent

A production-grade Retrieval-Augmented Generation (RAG) system that allows you to upload PDF documents and ask intelligent questions about their content using AI.

## 🚀 Features

- **PDF Document Processing**: Upload and automatically process PDF documents
- **Vector Search**: Advanced semantic search using OpenAI embeddings and Qdrant vector database
- **AI-Powered Q&A**: Ask questions and get intelligent answers with source citations
- **Event-Driven Architecture**: Built with Inngest for reliable workflow orchestration
- **Modern Web Interface**: Clean Streamlit UI for easy interaction
- **Production Ready**: Robust error handling and scalable architecture

## 🏗️ Architecture

- **Frontend**: Streamlit web interface
- **Backend**: FastAPI with Inngest integration
- **Vector Database**: Qdrant for semantic search
- **AI**: OpenAI GPT-4o-mini for question answering
- **Embeddings**: OpenAI text-embedding-3-large (3072 dimensions)
- **Orchestration**: Inngest for event-driven workflows

## 📋 Prerequisites

- Python 3.13+
- Docker (for Qdrant)
- OpenAI API Key
- Node.js (for Inngest CLI)

## 🛠️ Installation

1. **Clone the repository**:
   ```bash
   git clone https://github.com/zott1991/RAG-AI-Agent.git
   cd RAG-AI-Agent
   ```

2. **Install dependencies**:
   ```bash
   uv sync
   ```

3. **Set up environment variables**:
   Create a `.env` file with your OpenAI API key:
   ```bash
   OPENAI_API_KEY=your_openai_api_key_here
   INNGEST_API_BASE=http://127.0.0.1:8288/v1
   QDRANT_URL=http://localhost:6333
   ```

## 🚀 Quick Start

1. **Start Qdrant**:
   ```bash
   docker run -d --name qdrant -p 6333:6333 -v "${PWD}/qdrant_storage:/qdrant/storage" qdrant/qdrant
   ```

2. **Start Inngest Dev Server**:
   ```bash
   npx inngest-cli@latest dev
   ```

3. **Start the Application**:
   ```bash
   ./start_servers.bat
   ```
   Or manually start:
   ```bash
   # Terminal 1: FastAPI Server
   uv run python -m uvicorn main:app --host 0.0.0.0 --port 8000
   
   # Terminal 2: Streamlit Interface
   uv run streamlit run streamlit_app.py --server.port 8501
   ```

4. **Access the Application**:
   - **Web Interface**: http://localhost:8501
   - **API Documentation**: http://localhost:8000/docs
   - **Inngest Dashboard**: http://localhost:8288

## 📖 Usage

1. **Upload Documents**: Use the Streamlit interface to upload PDF files
2. **Process Documents**: Click "Process" to ingest and vectorize the content
3. **Ask Questions**: Use the query interface to ask questions about your documents
4. **Get AI Answers**: Receive intelligent responses with source citations

## 🔧 Configuration

### Environment Variables

- `OPENAI_API_KEY`: Your OpenAI API key (required)
- `INNGEST_API_BASE`: Inngest API endpoint (default: http://127.0.0.1:8288/v1)
- `QDRANT_URL`: Qdrant database URL (default: http://localhost:6333)

### Customization

- **Embedding Model**: Modify `EMBED_MODEL` in `data_loader.py`
- **Chunk Size**: Adjust `chunk_size` and `chunk_overlap` in `data_loader.py`
- **Vector Dimensions**: Update `EMBED_DIM` in `data_loader.py` and `vector_db.py`

## 📁 Project Structure

```
RAG-AI-Agent/
├── main.py                 # FastAPI application with Inngest functions
├── streamlit_app.py        # Streamlit web interface
├── data_loader.py          # PDF processing and embedding generation
├── vector_db.py            # Qdrant vector database operations
├── custom_types.py         # Pydantic models for type safety
├── pyproject.toml          # Python dependencies
├── start_servers.bat       # Windows batch script to start all servers
├── uploads/                # Directory for uploaded PDF files
└── qdrant_storage/         # Qdrant database storage
```

## 🧪 Testing

The application includes comprehensive error handling and logging. Check the Inngest dashboard at http://localhost:8288 for detailed execution logs and function status.

## 🔍 Troubleshooting

### Common Issues

1. **"never received response while sending events"**: Ensure Inngest server is running
2. **"OutputTooSmall" error**: Clear Qdrant collection and reprocess documents
3. **Timeout errors**: Increase timeout in `streamlit_app.py` or simplify queries

### Logs

- **Inngest**: Check the terminal running `npx inngest-cli@latest dev`
- **FastAPI**: Check the terminal running the uvicorn server
- **Streamlit**: Check the browser console or terminal

## 🚀 Production Deployment

For production deployment:

1. Use a production Inngest account
2. Deploy Qdrant to a managed service
3. Use environment-specific configuration
4. Implement proper authentication and authorization
5. Set up monitoring and alerting

## 📄 License

This project is open source and available under the MIT License.

## 🤝 Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

## 📞 Support

For support, please open an issue in this repository.

---

**Built with ❤️ using FastAPI, Streamlit, Inngest, Qdrant, and OpenAI**

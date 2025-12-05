# PDF Chat Application

A full-stack application for chatting with PDF documents using AI. Upload PDFs and ask questions to get instant answers powered by LangChain and OpenAI.

## 🚀 Features

- **PDF Upload & Processing**: Drag-and-drop or click to upload PDF files
- **AI-Powered Chat**: Ask questions and get contextual answers from your documents
- **Vector Search**: Fast and accurate document retrieval using Qdrant
- **Caching**: Redis-based caching for improved performance
- **Modern UI**: Beautiful, responsive interface with glassmorphism design
- **Real-time Updates**: Live chat with typing indicators

## 🏗️ Architecture

### Backend
- **FastAPI**: High-performance Python web framework
- **LangChain**: LLM orchestration and RAG implementation
- **Qdrant**: Vector database for semantic search
- **Redis**: Caching and session management
- **OpenAI**: GPT-3.5 for chat and embeddings

### Frontend
- **Vanilla JavaScript**: No framework dependencies
- **Modern CSS**: Glassmorphism, gradients, and animations
- **Responsive Design**: Works on desktop and mobile

## 📋 Prerequisites

- Python 3.9+
- Docker and Docker Compose
- OpenAI API key

## 🛠️ Setup Instructions

### 1. Start Infrastructure Services

Start Qdrant and Redis using Docker Compose:

```bash
docker-compose up -d
```

Verify services are running:

```bash
docker-compose ps
```

### 2. Configure Backend

Navigate to the backend directory and set up environment:

```bash
cd backend
cp .env.example .env
```

Edit `.env` and add your OpenAI API key:

```
OPENAI_API_KEY=your_actual_api_key_here
```

### 3. Install Python Dependencies

```bash
pip install -r requirements.txt
```

### 4. Start Backend Server

```bash
uvicorn app.main:app --reload --port 8000
```

The API will be available at `http://localhost:8000`

API documentation: `http://localhost:8000/docs`

### 5. Start Frontend

Open a new terminal and navigate to the frontend directory:

```bash
cd frontend
python -m http.server 3000
```

Open your browser and visit: `http://localhost:3000`

## 📖 Usage

1. **Upload a PDF**: Click the upload area or drag-and-drop a PDF file
2. **Wait for Processing**: The PDF will be processed and split into chunks
3. **Ask Questions**: Type your question in the chat input
4. **Get Answers**: The AI will respond with relevant information from your documents
5. **View Sources**: See which document chunks were used to generate the answer

## 🔧 Configuration

Edit `backend/.env` to customize:

- `LLM_MODEL`: OpenAI model to use (default: gpt-3.5-turbo)
- `EMBEDDING_MODEL`: Embedding model (default: text-embedding-ada-002)
- `CHUNK_SIZE`: Text chunk size for splitting (default: 1000)
- `CHUNK_OVERLAP`: Overlap between chunks (default: 200)
- `MAX_FILE_SIZE`: Maximum PDF file size in bytes (default: 10MB)

## 🌐 API Endpoints

### PDF Management
- `POST /api/pdf/upload` - Upload a PDF file
- `GET /api/pdf/list` - List all uploaded documents
- `DELETE /api/pdf/{document_id}` - Delete a document

### Chat
- `POST /api/chat` - Send a chat message
- `GET /api/chat/history/{session_id}` - Get chat history
- `DELETE /api/chat/history/{session_id}` - Clear chat history

### Health
- `GET /health` - Check service health status

## 🐛 Troubleshooting

### Qdrant Connection Error
Ensure Qdrant is running:
```bash
docker-compose ps
docker-compose logs qdrant
```

### Redis Connection Error
Check Redis status:
```bash
docker-compose logs redis
```

### OpenAI API Error
Verify your API key is correct in `.env` and you have sufficient credits.

## 🎨 Customization

### Frontend Styling
Edit `frontend/style.css` to customize colors, spacing, and animations. CSS variables are defined at the top of the file.

### Backend Logic
- `app/services/chat_service.py` - Modify chat prompts and RAG logic
- `app/services/pdf_service.py` - Adjust PDF processing and chunking
- `app/config.py` - Change default settings

## 📦 Project Structure

```
file-chat/
├── backend/
│   ├── app/
│   │   ├── routes/          # API endpoints
│   │   ├── services/        # Business logic
│   │   ├── config.py        # Configuration
│   │   ├── models.py        # Pydantic models
│   │   └── main.py          # FastAPI app
│   ├── requirements.txt     # Python dependencies
│   └── .env.example         # Environment template
├── frontend/
│   ├── index.html          # Main HTML
│   ├── style.css           # Styles
│   └── app.js              # JavaScript logic
└── docker-compose.yml      # Infrastructure services
```

## 🚀 Production Deployment

For production:

1. Use a production ASGI server (Gunicorn + Uvicorn workers)
2. Set up proper authentication
3. Use managed services for Qdrant and Redis
4. Implement rate limiting
5. Add monitoring and logging
6. Use environment-specific configurations
7. Enable HTTPS

## 📝 License

This project is open source and available under the MIT License.

## 🤝 Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

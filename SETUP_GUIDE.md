# Quick Setup Guide - Free Local Embeddings

## What Changed

I've configured your application to use **FREE local embeddings** instead of OpenAI embeddings. This means:

✅ **No API costs** for embeddings
✅ **Works offline** after initial model download  
✅ **No API key required** for document processing
✅ You still need OpenAI API key for the chat LLM (GPT-3.5-turbo)

## Configuration

Add this to your `.env` file:

```bash
# Use free local embeddings (no cost!)
USE_LOCAL_EMBEDDINGS=true

# OpenAI API key (only needed for chat responses, not embeddings)
OPENAI_API_KEY=your_key_here
```

## What Happens Now

1. **Embeddings**: Uses `all-MiniLM-L6-v2` from HuggingFace (runs on your CPU, free)
2. **Chat**: Still uses OpenAI GPT-3.5-turbo (requires API key)

## First Run

The first time you upload a PDF, the embedding model (~90MB) will download automatically. After that, it's instant!

## To Start the Application

1. **Make sure Qdrant and Redis are running:**
   ```bash
   docker-compose up -d
   ```

2. **Update your .env file:**
   ```bash
   cd backend
   # Edit .env and add:
   USE_LOCAL_EMBEDDINGS=true
   OPENAI_API_KEY=your_actual_key
   ```

3. **Start the backend:**
   ```bash
   uvicorn app.main:app --reload --port 8000
   ```

4. **Frontend is already running** on port 3000

## Troubleshooting

If you see "Connection refused" errors, make sure Docker containers are running:
```bash
docker-compose ps
```

Should show both `pdf-chat-qdrant` and `pdf-chat-redis` as "Up"

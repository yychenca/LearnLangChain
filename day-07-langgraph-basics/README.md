# Day 7 Project: Stateful Chatbot

## Project Overview

Build a production-ready stateful chatbot using LangGraph that:
- Maintains conversation history across sessions
- Persists state to database
- Supports multiple concurrent users
- Includes a web interface
- Handles errors gracefully

## Architecture

```

 Frontend (Streamlit UI)
 (port 8501)


 HTTP


 Backend (FastAPI)
 (port 8000)


 LangGraph


 SQLite DB (Checkpoints)
 conversations

```

## Project Structure

```
day-07-langgraph-basics/
 README.md # This file
 instructions.md # Step-by-step guide
 lesson.html # Web lesson
 lesson.ipynb # Interactive tutorial

 backend/
 app.py # FastAPI application
 graph.py # LangGraph chatbot
 models.py # Data models
 requirements.txt # Backend dependencies

 frontend/
 app.py # Streamlit UI
 requirements.txt # Frontend dependencies

 tests/
 test_graph.py # Graph tests
 test_api.py # API tests
 test_integration.py # End-to-end tests
```

## Features

### Core Features
- [x] Stateful conversation management
- [x] SQLite persistence
- [x] Multi-user support
- [x] Conversation history
- [x] RESTful API
- [x] Web interface

### Advanced Features
- [ ] Streaming responses
- [ ] Conversation export
- [ ] Message editing
- [ ] Response regeneration
- [ ] System message configuration

## Tech Stack

- **LangGraph**: State management and orchestration
- **FastAPI**: Backend API
- **Streamlit**: Frontend UI
- **SQLite**: State persistence
- **Pytest**: Testing
- **LangChain**: LLM integration

## Quick Start

### 1. Setup Environment

```bash
# From course root directory
cd day-07-langgraph-basics

# Install backend dependencies
cd backend
pip install -r requirements.txt

# Install frontend dependencies
cd ../frontend
pip install -r requirements.txt
```

### 2. Start Backend

```bash
cd backend
python app.py
# Server starts on http://localhost:8000
```

### 3. Start Frontend

```bash
# In a new terminal
cd frontend
streamlit run app.py
# UI opens at http://localhost:8501
```

### 4. Use the Chatbot

1. Open http://localhost:8501 in your browser
2. Enter your name
3. Start chatting!
4. Your conversation is automatically saved

## API Endpoints

### POST /chat
Send a message and get a response.

**Request:**
```json
{
 "message": "Hello!",
 "thread_id": "user_123"
}
```

**Response:**
```json
{
 "response": "Hello! How can I help you today?",
 "thread_id": "user_123",
 "message_count": 2
}
```

### GET /history/{thread_id}
Get conversation history.

**Response:**
```json
{
 "thread_id": "user_123",
 "messages": [
 {"role": "user", "content": "Hello!"},
 {"role": "assistant", "content": "Hello! How can I help you today?"}
 ]
}
```

### DELETE /history/{thread_id}
Clear conversation history.

**Response:**
```json
{
 "message": "History cleared",
 "thread_id": "user_123"
}
```

## Development

### Run Tests

```bash
# Install test dependencies
pip install pytest pytest-asyncio httpx

# Run all tests
pytest tests/

# Run specific test file
pytest tests/test_graph.py -v

# Run with coverage
pytest --cov=backend tests/
```

### Code Style

```bash
# Format code
black backend/ frontend/

# Lint
flake8 backend/ frontend/

# Type check
mypy backend/
```

## Deployment

### Docker (Optional)

```bash
# Build
docker build -t chatbot-backend ./backend
docker build -t chatbot-frontend ./frontend

# Run
docker run -p 8000:8000 chatbot-backend
docker run -p 8501:8501 chatbot-frontend
```

### Production Considerations

- Use PostgreSQL instead of SQLite for multi-instance deployment
- Add authentication/authorization
- Implement rate limiting
- Add monitoring and logging
- Use HTTPS
- Set up CI/CD pipeline

## Troubleshooting

### Backend won't start
- Check port 8000 isn't already in use
- Verify all dependencies installed: `pip install -r requirements.txt`
- Check `.env` file exists with API keys

### Frontend won't connect
- Ensure backend is running on port 8000
- Check `backend/app.py` has `host="0.0.0.0"`
- Verify no firewall blocking connections

### Conversation not persisting
- Check `conversations.db` file is being created
- Verify write permissions in backend directory
- Check logs for SQLite errors

### LLM not responding
- Verify `.env` file has correct API keys
- Check LLM provider is accessible
- Review backend logs for errors

## Learning Objectives

By completing this project, you'll learn:
- [x] How to build stateful applications with LangGraph
- [x] State persistence with checkpointers
- [x] Multi-user conversation management
- [x] RESTful API design for AI applications
- [x] Full-stack AI application development
- [x] Testing stateful systems

## Next Steps

1. Complete the basic implementation
2. Add streaming support
3. Implement conversation export
4. Add user authentication
5. Deploy to production

## Resources

- [LangGraph Documentation](https://langchain-ai.github.io/langgraph/)
- [FastAPI Documentation](https://fastapi.tiangolo.com/)
- [Streamlit Documentation](https://docs.streamlit.io/)

## License

MIT License - Part of the LangChain Course

---

**Estimated Time:** 60-90 minutes
**Difficulty:** Medium-Hard
**Prerequisites:** Days 1-6 complete

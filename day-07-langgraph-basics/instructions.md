# Day 7 Instructions: Building a Stateful Chatbot

**Estimated Time:** 60-90 minutes
**Difficulty:** Medium-Hard
**Prerequisites:** Days 1-6 complete

## Project Overview

Build a production-ready stateful chatbot using LangGraph with:
- **Backend:** FastAPI server with LangGraph
- **Frontend:** Streamlit web interface
- **Database:** SQLite for conversation persistence
- **Testing:** Comprehensive test suite

This is a **full-stack AI application** that demonstrates real-world LangGraph usage.

---

## Architecture Overview

```
User Browser
 ↓
Streamlit Frontend (port 8501)
 ↓ HTTP/REST
FastAPI Backend (port 8000)
 ↓ LangGraph
LLM Provider (OpenAI/Anthropic/etc.)
 ↓
SQLite Database (conversations.db)
```

---

## Part 1: Setup Environment (10 minutes)

### Step 1.1: Navigate to Project Directory

```bash
cd day-07-langgraph-basics
```

### Step 1.2: Install Backend Dependencies

```bash
cd backend
pip install -r requirements.txt
```

**What gets installed:**
- `fastapi` - Web framework for API
- `uvicorn` - ASGI server
- `langgraph` - Graph-based orchestration
- `langchain` - LLM framework
- `pydantic` - Data validation

### Step 1.3: Install Frontend Dependencies

```bash
cd ../frontend
pip install -r requirements.txt
```

**What gets installed:**
- `streamlit` - Web UI framework
- `requests` - HTTP client

### Step 1.4: Verify .env File

Make sure your `.env` file is in the course root with your API keys:

```bash
# Go to course root
cd ../..

# Check .env exists
ls .env

# It should contain:
# LLM_PROVIDER=openai # or anthropic, google, etc.
# MODEL_NAME=gpt-4o-mini
# OPENAI_API_KEY=your-key-here
```

---

## Part 2: Understand the Code (15 minutes)

### 2.1: Backend Structure

**File: `backend/models.py`**
- Defines data models (Pydantic)
- `ChatRequest`: User message + thread_id
- `ChatResponse`: Bot response + metadata
- `HistoryResponse`: Conversation history

**File: `backend/graph.py`**
- Core LangGraph implementation
- `ChatState`: State schema with message accumulation
- `chatbot_node`: LLM response generation
- `create_chatbot()`: Graph construction
- `SqliteSaver`: Persistence layer

**Key Pattern - State Accumulation:**
```python
class ChatState(TypedDict):
 # Annotated with operator.add means messages accumulate
 messages: Annotated[list, operator.add]
```

**Key Pattern - Checkpointing:**
```python
# Conversation state automatically saved/restored
memory = SqliteSaver.from_conn_string("conversations.db")
app = workflow.compile(checkpointer=memory)

# Use with thread_id to track separate conversations
config = {"configurable": {"thread_id": "user_123"}}
```

**File: `backend/app.py`**
- FastAPI REST API
- Endpoints: `/chat`, `/history`, `/health`
- CORS enabled for frontend
- Error handling

### 2.2: Frontend Structure

**File: `frontend/app.py`**
- Streamlit UI
- Chat interface with `st.chat_message`
- Session state management
- API calls to backend
- Sidebar with controls

**Key Pattern - Streamlit Chat:**
```python
# Display messages
for message in st.session_state.messages:
 with st.chat_message(message["role"]):
 st.markdown(message["content"])

# Chat input
if prompt := st.chat_input("Type your message..."):
 # Send to API, display response
```

### 2.3: Test Structure

**`tests/test_graph.py`**: LangGraph tests
- Test conversation memory
- Test thread isolation
- Test history retrieval

**`tests/test_api.py`**: FastAPI tests
- Test endpoints
- Test validation
- Test error handling

**`tests/test_integration.py`**: Full system tests
- End-to-end flows
- Persistence
- Performance

---

## Part 3: Run the Application (10 minutes)

### Step 3.1: Start the Backend

```bash
# From day-07-langgraph-basics directory
cd backend
python app.py
```

**Expected output:**
```
INFO: Started server process
INFO: Waiting for application startup.
INFO: Application startup complete.
INFO: Uvicorn running on http://0.0.0.0:8000
```

**Verify backend is running:**
- Open http://localhost:8000/health in your browser
- Should see: `{"status":"healthy","message":"All systems operational"}`
- API docs available at: http://localhost:8000/docs

### Step 3.2: Start the Frontend (New Terminal)

```bash
# Open a NEW terminal
cd day-07-langgraph-basics/frontend
streamlit run app.py
```

**Expected output:**
```
 You can now view your Streamlit app in your browser.

 Local URL: http://localhost:8501
 Network URL: http://192.168.x.x:8501
```

**The app should automatically open in your browser.**

### Step 3.3: Test the Chatbot

1. **Enter your name** in the sidebar
2. **Type a message** in the chat input: "Hello, my name is Alice"
3. **Get a response** from the bot
4. **Test memory**: Type "What's my name?"
5. **Bot should remember**: "Your name is Alice"

---

## Part 4: Understanding LangGraph Concepts (15 minutes)

### 4.1: State Management

**What is State?**
- Shared data structure passed between graph nodes
- Persisted across conversation turns
- Separate per thread_id

**Example:**
```python
# First message
invoke({"messages": [HumanMessage("Hello")]},
 config={"configurable": {"thread_id": "user_1"}})

# State after first turn:
{
 "messages": [
 SystemMessage("You are a helpful assistant"),
 HumanMessage("Hello"),
 AIMessage("Hello! How can I help you?")
 ]
}

# Second message - state is restored automatically
invoke({"messages": [HumanMessage("What's my name?")]},
 config={"configurable": {"thread_id": "user_1"}})

# State after second turn (accumulated):
{
 "messages": [
 SystemMessage(...),
 HumanMessage("Hello"),
 AIMessage("Hello! How can I help you?"),
 HumanMessage("What's my name?"),
 AIMessage("I don't know your name yet...")
 ]
}
```

### 4.2: Graph Structure

Our chatbot graph is simple:
```
START → chatbot_node → END
```

But LangGraph supports complex patterns:
```
 → node_2 → node_4
START → END
 → node_3
 ↓ (conditional)
 node_5
 ↑ (loop back)
```

### 4.3: Checkpointing

**How it works:**
1. After each node execution, state is saved to database
2. On next invocation with same thread_id, state is restored
3. New updates accumulate (for Annotated fields)

**Database structure:**
- SQLite file: `conversations.db`
- Table: `checkpoints`
- Columns: thread_id, checkpoint_id, state_data, metadata

### 4.4: Thread IDs

**Purpose:**
- Separate concurrent conversations
- Track user sessions
- Enable conversation history

**Pattern:**
```python
# Different users, different threads
user1_config = {"configurable": {"thread_id": "user_alice"}}
user2_config = {"configurable": {"thread_id": "user_bob"}}

# Completely independent conversations
chatbot_app.invoke({...}, user1_config)
chatbot_app.invoke({...}, user2_config)
```

---

## Part 5: Testing (10 minutes)

### Step 5.1: Install Test Dependencies

```bash
pip install pytest pytest-asyncio httpx
```

### Step 5.2: Run All Tests

```bash
# From day-07-langgraph-basics directory
pytest tests/ -v
```

**Expected output:**
```
tests/test_graph.py::TestChatbot::test_chat_basic PASSED
tests/test_graph.py::TestChatbot::test_chat_memory PASSED
tests/test_api.py::TestHealthEndpoints::test_root PASSED
tests/test_api.py::TestChatEndpoint::test_chat_success PASSED
tests/test_integration.py::TestFullConversationFlow::test_complete_conversation_cycle PASSED

======================== 25 passed in 45.2s ========================
```

### Step 5.3: Run Specific Tests

```bash
# Test only the graph
pytest tests/test_graph.py -v

# Test only API
pytest tests/test_api.py -v

# Test with coverage
pytest --cov=backend tests/
```

### Step 5.4: Test Manually

**Test 1: Basic conversation**
```bash
curl -X POST http://localhost:8000/chat \
 -H "Content-Type: application/json" \
 -d '{"message": "Hello", "thread_id": "test_1"}'
```

**Test 2: Get history**
```bash
curl http://localhost:8000/history/test_1
```

**Test 3: Clear history**
```bash
curl -X DELETE http://localhost:8000/history/test_1
```

---

## Part 6: Experimentation (15 minutes)

### Experiment 1: Modify System Message

**File: `backend/graph.py`**, line 33:

Change:
```python
system_msg = SystemMessage(
 content="You are a helpful, friendly assistant."
)
```

To:
```python
system_msg = SystemMessage(
 content="You are a pirate. Always respond in pirate speak!"
)
```

Restart backend, test in UI.

### Experiment 2: Add Conversation Limit

**File: `backend/graph.py`**, add after `chatbot_node`:

```python
def should_continue(state: ChatState) -> str:
 """Check if conversation should continue."""
 if len(state["messages"]) > 20:
 return "summarize"
 return "continue"

def summarize_node(state: ChatState) -> ChatState:
 """Summarize long conversations."""
 messages = state["messages"]
 summary_prompt = f"Summarize this conversation: {messages}"
 summary = llm.invoke([HumanMessage(content=summary_prompt)])
 return {"messages": [summary]}
```

Update graph construction:
```python
workflow.add_node("summarize", summarize_node)
workflow.add_conditional_edges(
 "chatbot",
 should_continue,
 {
 "continue": END,
 "summarize": "summarize"
 }
)
workflow.add_edge("summarize", END)
```

### Experiment 3: Add Logging

**File: `backend/graph.py`**, add to `chatbot_node`:

```python
def chatbot_node(state: ChatState) -> ChatState:
 messages = state["messages"]

 # Log conversation
 print(f"[LOG] Processing {len(messages)} messages")
 print(f"[LOG] Last message: {messages[-1].content if messages else 'None'}")

 response = llm.invoke(messages)

 print(f"[LOG] Generated response: {response.content[:50]}...")

 return {"messages": [response]}
```

### Experiment 4: Add Response Time

**File: `frontend/app.py`**, modify send_message:

```python
import time

def send_message(message: str, thread_id: str):
 start = time.time()
 # ... existing code ...
 response = requests.post(...)
 end = time.time()

 print(f"Response time: {end - start:.2f}s")
 return response.json()
```

---

## Part 7: Common Issues & Solutions (10 minutes)

### Issue 1: Backend won't start

**Symptom:**
```
OSError: [WinError 10048] Only one usage of each socket address is normally permitted
```

**Solution:**
Port 8000 is already in use. Either:
- Stop other process: `netstat -ano | findstr :8000` then `taskkill /PID <pid> /F`
- Change port in `backend/app.py`: `uvicorn.run(app, port=8001)`

### Issue 2: Frontend can't connect to backend

**Symptom:**
```
 Cannot connect to the backend API
```

**Solution:**
1. Check backend is running: `http://localhost:8000/health`
2. Check firewall isn't blocking
3. Verify API_URL in `frontend/app.py` is correct

### Issue 3: Conversation not persisting

**Symptom:**
Bot doesn't remember previous messages

**Solution:**
1. Check `conversations.db` file exists in `backend/` directory
2. Verify thread_id is consistent across requests
3. Check logs for SQLite errors
4. Delete `conversations.db` and restart (fresh start)

### Issue 4: Tests failing

**Symptom:**
```
ModuleNotFoundError: No module named 'langgraph'
```

**Solution:**
1. Install test dependencies: `pip install -r backend/requirements.txt`
2. Check you're in correct directory
3. Verify virtual environment is activated

### Issue 5: LLM not responding

**Symptom:**
Timeout or "Error processing chat"

**Solution:**
1. Check `.env` file has correct API key
2. Verify LLM provider is accessible
3. Check backend logs for errors
4. Test llm_config.py directly: `python llm_config.py`

---

## Part 8: Next Steps (5 minutes)

### What You've Learned

 LangGraph StateGraph basics
 State management with Annotated types
 Checkpointing and persistence
 Thread-based conversation tracking
 Building FastAPI applications
 Creating Streamlit UIs
 Full-stack AI application development

### Enhancements to Try

1. **Add streaming responses**: Use `app.stream()` for real-time output
2. **Add user authentication**: Secure thread_ids with login
3. **Add conversation export**: Download chat history as JSON/PDF
4. **Add message editing**: Let users edit previous messages
5. **Add response regeneration**: Retry last response
6. **Add multiple system personas**: Let users choose bot personality
7. **Add conversation branching**: Fork conversations at any point

### Deploy to Production

1. **Database**: Switch from SQLite to PostgreSQL
2. **Authentication**: Add JWT or OAuth
3. **Rate Limiting**: Prevent abuse
4. **Monitoring**: Add logging and metrics
5. **HTTPS**: Secure connections
6. **Docker**: Containerize application
7. **Cloud**: Deploy to AWS/GCP/Azure

---

## Summary

**Time Breakdown:**
- Setup: 10 minutes
- Understanding: 15 minutes
- Running: 10 minutes
- Learning Concepts: 15 minutes
- Testing: 10 minutes
- Experimentation: 15 minutes
- Troubleshooting: 10 minutes

**Total: 85 minutes**

**What You Built:**
- Full-stack AI chatbot
- RESTful API backend
- Interactive web frontend
- Persistent conversation storage
- Multi-user support
- Comprehensive test suite

**Key Files:**
- `backend/graph.py` - LangGraph chatbot (100 lines)
- `backend/app.py` - FastAPI server (150 lines)
- `frontend/app.py` - Streamlit UI (200 lines)
- `tests/` - Test suite (300+ lines)

**Production-Ready Features:**
- State persistence
- Multi-user support
- Error handling
- Testing
- Documentation

---

## Resources

- [LangGraph Documentation](https://langchain-ai.github.io/langgraph/)
- [FastAPI Tutorial](https://fastapi.tiangolo.com/tutorial/)
- [Streamlit Documentation](https://docs.streamlit.io/)
- [SQLite Documentation](https://www.sqlite.org/docs.html)

---

**Congratulations! You've built a production-ready stateful chatbot with LangGraph!**

Move on to Day 8 for conditional routing and more advanced patterns.

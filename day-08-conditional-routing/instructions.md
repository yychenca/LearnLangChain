# Day 8 Instructions: Conditional Routing & Cycles

**Estimated Time:** 90-120 minutes
**Difficulty:** Medium-Hard
**Prerequisites:** Day 7 complete

## Project Overview

Build an **intelligent customer support routing system** using LangGraph with:
- **Backend:** FastAPI server with conditional routing logic
- **Frontend:** Streamlit web interface with routing visualization
- **Routing:** Intelligent classification to specialized agents
- **Cycles:** Clarification loops for ambiguous requests
- **Escalation:** Automatic escalation for complex issues
- **Testing:** Comprehensive test suite

This demonstrates **real-world conditional routing** and **cycle patterns** in LangGraph.

---

## Architecture Overview

```
Customer Request
 ↓
[Classifier Node]
 ↓
[Conditional Router]
 → Technical Agent (bugs, errors)
 → Billing Agent (payments, invoices)
 → Sales Agent (pricing, demos)
 → General Agent (FAQs)
 → Clarification Node → [CYCLE BACK]
 → Escalation Node (critical issues)
```

**Key Features:**
- **Conditional edges** - Route based on message content
- **Clarification loops** - Cycle back until request is clear
- **Specialized agents** - Different handlers for different categories
- **Escalation paths** - Automatic handoff for complex issues

---

## Part 1: Setup Environment (10 minutes)

### Step 1.1: Navigate to Project Directory

```bash
cd day-08-conditional-routing
```

### Step 1.2: Install Backend Dependencies

```bash
cd backend
pip install -r requirements.txt
```

**What gets installed:**
- `fastapi` - Web framework for API
- `uvicorn` - ASGI server
- `langgraph` - Graph-based orchestration with conditional routing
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

## Part 2: Understand the Code (20 minutes)

### 2.1: Backend Structure

**File: `backend/models.py`**
- Pydantic models for API requests/responses
- `SupportRequest`: Customer request with thread_id, priority
- `RouteResponse`: Response with routing metadata (category, route_taken, confidence)
- `StatsResponse`: Routing statistics (category breakdown, escalation rate)

**File: `backend/agents.py`**
- Specialized agent implementations
- `TechnicalSupportAgent`: Handles bugs, crashes, errors
- `BillingSupportAgent`: Handles payments, invoices, refunds
- `SalesSupportAgent`: Handles pricing, demos, upgrades
- `GeneralSupportAgent`: Handles FAQs, general questions
- `ClarificationAgent`: Asks follow-up questions when unclear
- `EscalationAgent`: Handles escalations to human support

**Key Agent Pattern:**
```python
class TechnicalSupportAgent:
 def handle(self, messages, metadata):
 # Analyze request
 # Check if needs escalation
 if critical_issue:
 return {"response": "...", "escalate": True}

 # Handle normally
 response = llm.invoke(messages)
 return {"response": response.content}
```

**File: `backend/graph.py`** (MOST IMPORTANT)
- Core LangGraph implementation with conditional routing
- `SupportState`: State schema with messages, category, confidence, route_history
- Node functions: `classifier_node`, `clarification_node`, `technical_node`, etc.
- Routing functions: `route_after_classification`, `route_after_clarification`
- Graph construction with conditional edges and cycles

**Key Pattern - Conditional Routing:**
```python
workflow.add_conditional_edges(
 "classifier",
 route_after_classification,
 {
 "technical": "technical",
 "billing": "billing",
 "sales": "sales",
 "unclear": "clarification"
 }
)
```

**Key Pattern - Cycles:**
```python
workflow.add_conditional_edges(
 "clarification",
 route_after_clarification,
 {
 "clarify": "clarification", # LOOP BACK!
 "classify": "classifier",
 "general": "general"
 }
)
```

**File: `backend/app.py`**
- FastAPI REST API
- Endpoints: `/route`, `/history`, `/stats`, `/health`
- Statistics tracking for routing metrics
- CORS enabled for frontend

### 2.2: Frontend Structure

**File: `frontend/app.py`**
- Streamlit UI with routing visualization
- Chat interface with routing metadata display
- Statistics dashboard
- Quick test messages for different categories

**Key Feature - Route Visualization:**
Shows the path taken through the graph:
```
 classifier → technical_agent
```

### 2.3: Test Structure

**`tests/test_routing.py`**: Routing logic tests
- Test classification accuracy
- Test conditional routing decisions
- Test clarification loops
- Test escalation triggers

**`tests/test_agents.py`**: Agent tests
- Test each specialized agent
- Test escalation logic
- Test agent consistency

**`tests/test_integration.py`**: Full system tests
- End-to-end flows
- Multi-turn conversations
- Statistics tracking
- Performance tests

---

## Part 3: Run the Application (10 minutes)

### Step 3.1: Start the Backend

```bash
# From day-08-conditional-routing directory
cd backend
python app.py
```

**Expected output:**
```

 Customer Support Routing API
 Day 8: Conditional Routing & Cycles


INFO: Started server process
INFO: Application startup complete.
INFO: Uvicorn running on http://0.0.0.0:8000
```

**Verify backend is running:**
- Open http://localhost:8000/health in your browser
- Should see: `{"status":"healthy",...}`
- API docs available at: http://localhost:8000/docs

### Step 3.2: Start the Frontend (New Terminal)

```bash
# Open a NEW terminal
cd day-08-conditional-routing/frontend
streamlit run app.py
```

**Expected output:**
```
 You can now view your Streamlit app in your browser.

 Local URL: http://localhost:8501
```

**The app should automatically open in your browser.**

### Step 3.3: Test the Routing System

**Test 1: Technical Support Routing**
1. Click the " Technical" quick test button (or type):
 ```
 "My application crashes when I try to export data to CSV"
 ```
2. Observe:
 - Category classified as "technical"
 - High confidence score (>80%)
 - Routed to technical_agent
 - Response includes diagnostic questions

**Test 2: Billing Support Routing**
1. Click " Billing" or type:
 ```
 "I was charged twice for my monthly subscription"
 ```
2. Observe:
 - Category: "billing"
 - Routed to billing_agent
 - Empathetic, professional response

**Test 3: Clarification Loop**
1. Click " Unclear" or type:
 ```
 "I need help"
 ```
2. Observe:
 - System asks clarifying questions
 - Category: "unclear"
 - Clarification node in route history
3. Type more specific response:
 ```
 "I have a technical problem"
 ```
4. Observe:
 - Re-routes to technical support
 - Route history shows: clarification → classifier → technical

**Test 4: Escalation**
1. Click " Critical" or type:
 ```
 "Data loss! Multiple users affected, production is down!"
 ```
2. Observe:
 - Escalated flag set to true
 - Escalation node in route history
 - Response mentions ticket creation

---

## Part 4: Understanding LangGraph Concepts (20 minutes)

### 4.1: Conditional Edges

**What are they?**
Conditional edges allow the graph to **branch** to different nodes based on the **current state**.

**How they work:**
```python
# 1. Define routing function
def route_by_category(state):
 category = state["category"]
 if category == "technical":
 return "technical"
 elif category == "billing":
 return "billing"
 # ... etc
 return "general"

# 2. Add conditional edge
workflow.add_conditional_edges(
 "classifier", # Source node
 route_by_category, # Routing function
 { # Mapping
 "technical": "technical_node",
 "billing": "billing_node",
 "general": "general_node"
 }
)
```

**Key Points:**
- Routing function examines state and returns a string
- Mapping dict connects return values to node names
- Must define edges from ALL possible return values

### 4.2: Cycles in Graphs

**What are cycles?**
Cycles allow nodes to **loop back** to themselves or earlier nodes.

**Why use cycles?**
- Clarification dialogs (ask → answer → ask again)
- Iterative refinement (generate → critique → regenerate)
- Retry logic (try → fail → retry)

**Example - Clarification Loop:**
```python
def should_continue_clarifying(state):
 attempts = state["clarification_attempts"]
 if attempts < 3 and still_unclear:
 return "clarify" # Loop back
 else:
 return "proceed" # Exit loop

workflow.add_conditional_edges(
 "clarification",
 should_continue_clarifying,
 {
 "clarify": "clarification", # CYCLE!
 "proceed": "classifier"
 }
)
```

** Preventing Infinite Loops:**
Always have:
1. **Counter**: Track how many times you've looped
2. **Max limit**: Stop after N iterations
3. **Exit condition**: State change that breaks the loop
4. **Fallback**: Default path after max attempts

### 4.3: State Management

**State in Day 8:**
```python
class SupportState(TypedDict):
 messages: Annotated[list, operator.add] # Accumulate
 category: str # Replace
 confidence: float # Replace
 route_history: Annotated[list, operator.add] # Accumulate
 clarification_attempts: int # Replace
 escalated: bool # Replace
```

**Accumulation vs Replacement:**
- `Annotated[list, operator.add]`: Appends to list
- Plain type: Replaces value

**Tracking Route History:**
```python
def some_node(state):
 # ... do work ...
 return {
 "route_history": [{
 "node": "some_node",
 "timestamp": time.time()
 }]
 }
```

### 4.4: Routing Strategies

**Strategy 1: Classification-based**
```python
# Classify message, route to specialist
if "crash" in message or "error" in message:
 return "technical"
elif "payment" in message or "bill" in message:
 return "billing"
```

**Strategy 2: LLM-based**
```python
# Use LLM to classify
prompt = f"Classify this request: {message}"
result = llm.invoke(prompt)
category = result.content # "technical", "billing", etc.
```

**Strategy 3: Confidence-based**
```python
# Route based on confidence
if confidence > 0.8:
 return category # High confidence, proceed
else:
 return "clarify" # Low confidence, ask for clarification
```

**Strategy 4: Context-based**
```python
# Consider conversation history
if "technical" in past_routes and still_unresolved:
 return "escalate" # Been to tech already, escalate
```

---

## Part 5: Testing (15 minutes)

### Step 5.1: Install Test Dependencies

```bash
pip install pytest pytest-asyncio httpx
```

### Step 5.2: Run All Tests

```bash
# From day-08-conditional-routing directory
pytest tests/ -v
```

**Expected output:**
```
tests/test_routing.py::test_technical_classification PASSED
tests/test_routing.py::test_clarification_loop PASSED
tests/test_agents.py::test_technical_agent_escalates PASSED
tests/test_integration.py::test_complete_technical_flow PASSED

======================== 30+ passed ========================
```

### Step 5.3: Run Specific Tests

```bash
# Test only routing
pytest tests/test_routing.py -v

# Test only agents
pytest tests/test_agents.py -v

# Test with coverage
pytest --cov=backend tests/
```

### Step 5.4: Test Manually

**Test 1: Route a request**
```bash
curl -X POST http://localhost:8000/route \
 -H "Content-Type: application/json" \
 -d '{
 "message": "My app crashes",
 "thread_id": "test_1",
 "priority": "normal"
 }'
```

**Test 2: Get statistics**
```bash
curl http://localhost:8000/stats
```

**Test 3: Get history**
```bash
curl http://localhost:8000/history/test_1
```

---

## Part 6: Experimentation (20 minutes)

### Experiment 1: Add New Agent Type

**Scenario:** Add a "Product Feedback" agent for feature requests.

**Step 1:** Add agent to `backend/agents.py`:
```python
class ProductFeedbackAgent:
 def __init__(self):
 self.system_prompt = """You are a Product Feedback Specialist..."""

 def handle(self, messages, metadata=None):
 # ... implementation ...
 return {"response": "...", "escalate": False}

# Add to registry
AGENTS["feedback"] = ProductFeedbackAgent()
```

**Step 2:** Update classifier in `backend/graph.py`:
```python
# In classifier_node, add "feedback" as category option

# In route_after_classification, add:
elif category == "feedback":
 return "feedback"
```

**Step 3:** Add node to graph:
```python
workflow.add_node("feedback", feedback_node)
workflow.add_conditional_edges(
 "classifier",
 route_after_classification,
 {
 # ... existing routes ...
 "feedback": "feedback"
 }
)
```

**Step 4:** Test:
```bash
curl -X POST http://localhost:8000/route \
 -d '{"message": "I have a feature suggestion", "thread_id": "test_feedback"}'
```

### Experiment 2: Add Priority-Based Routing

**Modify `backend/graph.py` classifier:**
```python
def classifier_node(state: SupportState) -> SupportState:
 # ... existing classification ...

 # Check priority
 priority = state.get("metadata", {}).get("priority", "normal")

 if priority == "urgent":
 # Force escalation for urgent requests
 return {
 "category": "escalate",
 "confidence": 1.0,
 "escalation_reason": "urgent_priority"
 }

 # ... rest of classification ...
```

**Test:**
```bash
curl -X POST http://localhost:8000/route \
 -d '{
 "message": "Need help",
 "thread_id": "urgent_test",
 "priority": "urgent"
 }'
```

### Experiment 3: Add Sentiment Analysis

**Install:** `pip install textblob`

**Add to `backend/graph.py`:**
```python
from textblob import TextBlob

def classifier_node(state):
 message = state["messages"][-1].content

 # Analyze sentiment
 sentiment = TextBlob(message).sentiment.polarity

 if sentiment < -0.5: # Very negative
 # Route angry customers to priority queue
 return {
 "category": "escalate",
 "escalation_reason": "negative_sentiment"
 }

 # ... normal classification ...
```

### Experiment 4: Visualize the Graph

**Add to `backend/graph.py`:**
```python
if __name__ == "__main__":
 # Visualize graph
 try:
 from IPython.display import Image, display
 display(Image(support_app.get_graph().draw_mermaid_png()))
 except:
 print("Install pygraphviz for visualization")
```

**Run:**
```bash
cd backend
python graph.py
```

This generates a visual representation of your routing graph!

---

## Part 7: Common Issues & Solutions (10 minutes)

### Issue 1: Clarification Loop Never Exits

**Symptom:**
```
RecursionError: maximum recursion depth exceeded
```

**Solution:**
Check `max_clarifications` is set:
```python
state = {
 "max_clarifications": 3, # ← Make sure this is set!
 "clarification_attempts": 0
}
```

And that `route_after_clarification` respects it:
```python
if attempts >= max_attempts:
 return "general" # Exit loop
```

### Issue 2: Wrong Agent Handles Request

**Symptom:**
Technical issue gets routed to billing agent.

**Solution:**
1. Check classification prompt in `classifier_node`
2. Add more specific keywords to classification logic
3. Increase confidence threshold before routing
4. Test classification in isolation:
 ```bash
 pytest tests/test_routing.py::test_technical_classification -v
 ```

### Issue 3: Route History Not Showing

**Symptom:**
`route_history` is empty in response.

**Solution:**
Make sure each node returns route_history:
```python
def my_node(state):
 return {
 "messages": [...],
 "route_history": [{ # ← Add this!
 "node": "my_node",
 "timestamp": time.time()
 }]
 }
```

### Issue 4: Statistics Not Updating

**Symptom:**
`/stats` endpoint shows 0 requests.

**Solution:**
1. Check `update_stats()` is called in `/route` endpoint
2. Verify requests are actually completing successfully
3. Try `/reset-stats` to clear and restart

### Issue 5: Escalation Not Triggering

**Symptom:**
Critical issues aren't escalating.

**Solution:**
Check escalation keywords in `agents.py`:
```python
escalation_keywords = [
 "data loss", "corruption", "critical",
 "production down", "security breach"
]

if any(k in message.lower() for k in escalation_keywords):
 return {"escalate": True, ...}
```

---

## Part 8: Next Steps (5 minutes)

### What You've Learned

 Conditional edges for intelligent routing
 Cycles for clarification loops
 State-based decision making
 Specialized agents for different request types
 Escalation patterns
 Route history tracking
 Building production routing systems

### Enhancements to Try

1. **Add A/B Testing**: Test different routing strategies
2. **Implement Queue System**: Route to least-busy agent
3. **Add Sentiment Analysis**: Prioritize frustrated customers
4. **Knowledge Base Integration**: Check FAQ before routing
5. **Multi-language Support**: Route based on detected language
6. **Customer Tier Routing**: Premium customers get priority
7. **Time-based Routing**: Route differently based on time of day

### Real-World Applications

- **Customer Support**: Route support tickets intelligently
- **Sales Lead Qualification**: Route leads to appropriate sales rep
- **Content Moderation**: Route content to appropriate reviewer
- **Triage Systems**: Route medical/legal cases by urgency
- **Workflow Automation**: Route tasks based on content
- **Chatbot Routing**: Route to specialized sub-bots

---

## Summary

**Time Breakdown:**
- Setup: 10 minutes
- Understanding: 20 minutes
- Running: 10 minutes
- Learning Concepts: 20 minutes
- Testing: 15 minutes
- Experimentation: 20 minutes
- Troubleshooting: 10 minutes

**Total: 105 minutes**

**What You Built:**
- Intelligent routing system
- Conditional edge implementation
- Clarification loop with cycles
- Specialized agent system
- Escalation handling
- Route tracking and visualization
- Comprehensive test suite

**Key Files:**
- `backend/graph.py` - LangGraph routing (250+ lines)
- `backend/agents.py` - Specialized agents (300+ lines)
- `backend/app.py` - FastAPI server (200+ lines)
- `frontend/app.py` - Streamlit UI (250+ lines)
- `tests/` - Test suite (500+ lines)

**Production-Ready Features:**
- Intelligent classification
- Multi-path routing
- Clarification loops
- Escalation handling
- Statistics tracking
- Comprehensive testing

---

## Resources

- [LangGraph Conditional Routing Tutorial](https://langchain-ai.github.io/langgraph/tutorials/router/)
- [Building Multi-Agent Systems](https://langchain-ai.github.io/langgraph/tutorials/multi_agent/)
- [State Management in LangGraph](https://langchain-ai.github.io/langgraph/concepts/#state)

---

**Congratulations! You've mastered conditional routing and cycles in LangGraph!**

Move on to Day 9 for multi-agent systems and agent collaboration.

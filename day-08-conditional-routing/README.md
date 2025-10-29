# Day 8: Conditional Routing & Cycles

**Estimated Time:** 90-120 minutes
**Difficulty:** Medium-Hard
**Prerequisites:** Day 7 complete

## Project Overview

Build an **intelligent customer support routing system** that demonstrates:
- **Conditional routing** based on message content
- **Specialized agents** for different request types
- **Clarification loops** when input is ambiguous
- **Escalation paths** for complex issues
- **Full-stack implementation** with FastAPI + Streamlit

## What You'll Learn

 Conditional edges in LangGraph
 Dynamic routing logic
 Cycles and loops in graphs
 Multi-node decision trees
 State-based routing
 Building routing agents

## Architecture

```
User Request
 ↓
Classifier Node (analyzes request type)
 ↓

 Conditional Router

 • Technical Support → tech_agent
 • Billing → billing_agent
 • Sales → sales_agent
 • Unclear → clarify_node (loop)
 • Escalate → escalation_node

 ↓
Specialized Handler
 ↓
Response
```

## Project Structure

```
day-08-conditional-routing/
 README.md # This file
 lesson.html # Web-based lesson
 lesson.ipynb # Interactive tutorial
 instructions.md # Step-by-step guide
 backend/
 app.py # FastAPI server
 graph.py # LangGraph routing logic
 models.py # Pydantic models
 agents.py # Specialized agents
 requirements.txt
 frontend/
 app.py # Streamlit UI
 requirements.txt
 tests/
 test_routing.py # Routing tests
 test_agents.py # Agent tests
 test_integration.py # End-to-end tests
```

## Key Features

### 1. Intelligent Classification
- Analyzes user requests using LLM
- Categorizes into: technical, billing, sales, general
- Confidence scoring
- Ambiguity detection

### 2. Conditional Routing
```python
def route_request(state: SupportState) -> str:
 category = state["category"]
 if category == "technical":
 return "tech_support"
 elif category == "billing":
 return "billing_support"
 elif category == "sales":
 return "sales_support"
 elif category == "unclear":
 return "clarify"
 else:
 return "general_support"
```

### 3. Clarification Loops
- Detects ambiguous requests
- Asks follow-up questions
- Loops back until clear
- Maximum 3 clarification attempts

### 4. Specialized Agents
- **Technical Agent**: Troubleshooting, bug reports, feature requests
- **Billing Agent**: Payments, invoices, subscriptions
- **Sales Agent**: Pricing, demos, upgrades
- **General Agent**: FAQs, information requests

### 5. Escalation Handling
- Escalates complex issues
- Human handoff capability
- Priority queue system

## Quick Start

```bash
# 1. Install dependencies
cd backend && pip install -r requirements.txt
cd ../frontend && pip install -r requirements.txt

# 2. Start backend (Terminal 1)
cd backend
python app.py

# 3. Start frontend (Terminal 2)
cd frontend
streamlit run app.py

# 4. Test the system
# Try different request types:
# - "My application keeps crashing" → Technical
# - "I was charged twice" → Billing
# - "What's your enterprise pricing?" → Sales
# - "I need help" → Clarification loop
```

## API Endpoints

- `POST /route` - Route and handle customer request
- `GET /stats` - Get routing statistics
- `GET /history/{thread_id}` - Get conversation history
- `DELETE /reset/{thread_id}` - Reset conversation

## Testing

```bash
# Run all tests
pytest tests/ -v

# Test specific routing scenarios
pytest tests/test_routing.py -v

# Test agents
pytest tests/test_agents.py -v

# Integration tests
pytest tests/test_integration.py -v
```

## Learning Path

1. **Start with lesson.html** - Understand conditional routing theory
2. **Work through lesson.ipynb** - Build routing graphs step-by-step
3. **Follow instructions.md** - Complete the full application
4. **Experiment** - Add new agent types and routing rules

## Advanced Concepts

### Conditional Edges
```python
workflow.add_conditional_edges(
 "classifier",
 route_request,
 {
 "tech_support": "technical_agent",
 "billing_support": "billing_agent",
 "sales_support": "sales_agent",
 "clarify": "clarification_node",
 "general_support": "general_agent"
 }
)
```

### Cycles for Clarification
```python
def should_clarify(state: SupportState) -> str:
 if state["clarity_score"] < 0.6 and state["clarification_attempts"] < 3:
 return "clarify"
 return "route"

workflow.add_conditional_edges(
 "clarification_node",
 should_clarify,
 {
 "clarify": "clarification_node", # Loop back
 "route": "classifier" # Continue to routing
 }
)
```

## Enhancements to Try

1. **Add sentiment analysis** - Detect frustrated customers, prioritize
2. **Implement ticket system** - Create support tickets automatically
3. **Add analytics dashboard** - Visualize routing patterns
4. **Multi-language support** - Route based on language
5. **Knowledge base integration** - Check FAQ before routing
6. **Agent load balancing** - Distribute based on agent availability
7. **Real-time notifications** - Alert agents of new requests

## Production Considerations

- Rate limiting per user
- Authentication and authorization
- Logging all routing decisions
- Monitoring agent performance
- A/B testing routing strategies
- Database for ticket persistence
- Queue system for high volume

## Resources

- [LangGraph Conditional Routing](https://langchain-ai.github.io/langgraph/tutorials/router/)
- [Building Multi-Agent Systems](https://langchain-ai.github.io/langgraph/tutorials/multi_agent/)
- [FastAPI Advanced Patterns](https://fastapi.tiangolo.com/advanced/)

---

**Ready to build intelligent routing systems? Start with `lesson.html` or jump into `instructions.md`!**

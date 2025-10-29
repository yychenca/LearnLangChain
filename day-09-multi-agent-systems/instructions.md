# Day 9 Instructions: Multi-Agent Systems

**Estimated Time:** 90-120 minutes
**Difficulty:** Hard
**Prerequisites:** Days 7-8 complete

## Project Overview

Build a **collaborative multi-agent system** where specialized agents work together:
- **Research Agent**: Gathers information
- **Writer Agent**: Creates content
- **Critic Agent**: Reviews and provides feedback
- **Synthesizer**: Combines outputs into polished result
- **Coordinator**: Manages agent collaboration
- **Coder & Analyst**: Specialized for code and data analysis

This demonstrates **real-world agent collaboration patterns**.

---

## Quick Start

### 1. Install Dependencies

```bash
cd day-09-multi-agent-systems/backend
pip install -r requirements.txt
cd ../frontend
pip install -r requirements.txt
```

### 2. Start Backend

```bash
cd backend
python app.py # Runs on port 8000
```

### 3. Start Frontend

```bash
# New terminal
cd frontend
streamlit run app.py # Runs on port 8501
```

### 4. Test Collaboration

**Task**: "Write a blog post about artificial intelligence"

**Watch agents collaborate**:
1. Research Agent → Gathers facts about AI
2. Writer Agent → Drafts blog post
3. Critic Agent → Reviews and provides feedback
4. Writer Agent → Refines based on feedback
5. Synthesizer → Produces final polished post

---

## Key Concepts

### 1. Agent Specialization

Each agent has a specific role:
- **Research**: Information gathering, fact-checking
- **Writer**: Content creation, clear communication
- **Critic**: Quality review, constructive feedback
- **Synthesizer**: Combining outputs, conflict resolution

### 2. Collaboration Patterns

**Sequential Pipeline**:
```
Research → Write → Critique → Revise → Synthesize → END
```

**Iterative Refinement**:
```
Write → Critique → [quality_score < 8.5] → Write (with feedback)
 → [quality_score >= 8.5] → Synthesize → END
```

### 3. State Management

Multi-agent state tracks the entire collaboration:
```python
class MultiAgentState(TypedDict):
 task: str # Original task
 research_results: str # From research agent
 draft_content: str # From writer/coder/analyst
 feedback: str # From critic
 final_output: str # From synthesizer
 agent_steps: Annotated[list, add] # Step-by-step history
 iteration_count: int # Refinement cycles
 quality_score: float # Quality rating
```

### 4. Quality-Driven Iteration

Agents iterate until quality threshold met:
```python
def should_iterate(state):
 if iteration < max_iterations and quality < 8.5:
 return "refine" # Go back to writer with feedback
 else:
 return "synthesize" # Finalize
```

---

## Architecture

### Workflow Selection

Different workflows for different task types:

**Content Creation**:
```
Research → Writer → Critic → [iterate] → Synthesizer
```

**Code Generation**:
```
Research → Coder → Critic → [iterate] → Synthesizer
```

**Data Analysis**:
```
Research → Analyst → Critic → [iterate] → Synthesizer
```

### Agent Communication

Agents communicate through shared state:
1. Research Agent populates `research_results`
2. Writer Agent reads `research_results`, produces `draft_content`
3. Critic Agent reads `draft_content`, produces `feedback`
4. Writer reads `feedback`, refines `draft_content`
5. Synthesizer combines all to create `final_output`

---

## API Endpoints

### POST /collaborate
Submit task to multi-agent system.

**Request**:
```json
{
 "task": "Write a blog post about AI",
 "task_id": "task_12345",
 "task_type": "content",
 "max_iterations": 3
}
```

**Response**:
```json
{
 "task_id": "task_12345",
 "final_output": "Artificial Intelligence: The Future...",
 "agent_steps": [...],
 "iterations": 2,
 "total_agents_used": 4,
 "total_duration": 15.3,
 "success": true,
 "quality_score": 9.2
}
```

### GET /agents
List all available agents and their capabilities.

### GET /stats
Get system performance metrics.

### GET /history/{task_id}
Get collaboration history for a task.

---

## Testing

### Manual Testing

**Test 1: Content Creation**
```bash
curl -X POST http://localhost:8000/collaborate \
 -H "Content-Type: application/json" \
 -d '{
 "task": "Write about renewable energy",
 "task_id": "test_1",
 "task_type": "content",
 "max_iterations": 2
 }'
```

**Test 2: Code Generation**
```bash
curl -X POST http://localhost:8000/collaborate \
 -d '{
 "task": "Create a Python function for binary search",
 "task_id": "test_2",
 "task_type": "code",
 "max_iterations": 1
 }'
```

---

## Example Tasks

### Task 1: Blog Post
**Input**: "Write a blog post about the benefits of meditation"

**Agent Flow**:
1. Research: Gathers facts about meditation benefits
2. Writer: Drafts engaging blog post
3. Critic: Scores 7.5/10, suggests more examples
4. Writer: Adds examples, improves flow
5. Critic: Scores 9.0/10, approves
6. Synthesizer: Polishes final version

### Task 2: Code with Documentation
**Input**: "Create a Python function to find prime numbers with tests"

**Agent Flow**:
1. Research: Reviews prime number algorithms
2. Coder: Writes efficient implementation
3. Critic: Reviews code quality, suggests improvements
4. Coder: Adds error handling, optimizes
5. Synthesizer: Combines code + docs

### Task 3: Business Analysis
**Input**: "Analyze the impact of AI on the job market"

**Agent Flow**:
1. Research: Gathers data on AI and employment
2. Analyst: Analyzes trends, identifies insights
3. Critic: Validates conclusions, suggests additions
4. Analyst: Adds supporting data
5. Synthesizer: Creates executive summary

---

## Advanced Features

### 1. Dynamic Agent Selection

Automatically selects appropriate workflow:
```python
if task_type == "code":
 workflow = code_app # Research → Coder → Critic
elif task_type == "analysis":
 workflow = analysis_app # Research → Analyst → Critic
else:
 workflow = content_app # Research → Writer → Critic
```

### 2. Quality Scoring

Critic agent evaluates output quality:
- Extracts score from feedback (e.g., "Quality Score: 8/10")
- Decides whether to iterate or finalize
- Tracks quality metrics over time

### 3. Agent Performance Tracking

Each agent tracks:
- Total tasks completed
- Average duration per task
- Success rate

### 4. Metadata Enrichment

Agents add metadata to steps:
- Word count
- Code lines
- Insight count
- Quality indicators

---

## Key Learnings

 **Agent Specialization**: Each agent has a focused role and expertise
 **Collaboration Patterns**: Sequential pipelines and iterative refinement
 **Shared State**: Agents communicate through common state
 **Quality-Driven Iteration**: Automatic refinement until quality threshold met
 **Workflow Selection**: Different patterns for different task types
 **Performance Tracking**: Monitor agent utilization and effectiveness

---

## Next Steps

1. **Complete Day 10**: Human-in-the-Loop & Persistence
2. **Experiment**: Add new agents (translator, summarizer, fact-checker)
3. **Enhance**: Implement parallel agent execution
4. **Optimize**: Add caching for similar tasks
5. **Scale**: Deploy multi-agent system to production

---

## Resources

- [LangGraph Multi-Agent Tutorial](https://langchain-ai.github.io/langgraph/tutorials/multi_agent/)
- [Supervisor Pattern](https://langchain-ai.github.io/langgraph/tutorials/multi_agent/agent_supervisor/)
- [Agent Communication](https://langchain-ai.github.io/langgraph/concepts/#multi-agent)

---

**Congratulations! You've built a collaborative multi-agent system!**

Ready for Day 10: Human-in-the-Loop & Persistence

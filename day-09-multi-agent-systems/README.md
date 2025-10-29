# Day 9: Deep Research Agent System

**Estimated Time:** 120-150 minutes
**Difficulty:** Advanced
**Prerequisites:** Days 7-8 complete

## Project Overview

Build an **advanced deep research agent** that conducts comprehensive, multi-step research on any topic:
- **Query Decomposition**: Break complex questions into sub-questions
- **Multi-Source Research**: Web search, knowledge retrieval, analysis
- **Information Validation**: Cross-reference and verify facts
- **Iterative Deepening**: Follow research trails, ask follow-up questions
- **Synthesis**: Generate comprehensive, cited research reports
- **Full-stack implementation** with FastAPI + Streamlit

This demonstrates **production-grade research automation** using advanced LangGraph patterns.

## What You'll Learn

 Multi-step research workflows
 Query decomposition and planning
 Iterative research with cycles
 Information validation and fact-checking
 Source citation and tracking
 Research report generation
 Advanced state management

## Architecture

```
Research Question
 ↓
[Planner Agent] - Decomposes question into sub-questions
 ↓
[Research Coordinator]
 ↓


Web Search Knowledge Base Academic Search Analysis
Agent Agent Agent Agent


 ↓
[Validator Agent] - Cross-checks facts
 ↓
[Follow-up Generator] - Identifies gaps
 ↓
[CYCLE if needed] → More research
 ↓
[Synthesizer Agent] - Generates final report
 ↓
[Citation Manager] - Adds proper citations
 ↓
Comprehensive Research Report
```

## Key Features

### 1. Intelligent Query Decomposition
```python
Question: "What is the impact of AI on healthcare?"

Planner breaks into:
- Sub-Q1: Current AI applications in healthcare
- Sub-Q2: Clinical outcomes data
- Sub-Q3: Economic impact and cost savings
- Sub-Q4: Ethical considerations
- Sub-Q5: Future trends and predictions
```

### 2. Multi-Source Research
- **Web Search Agent**: Real-time web searches (DuckDuckGo, Google)
- **Knowledge Base Agent**: Retrieves from internal knowledge
- **Academic Agent**: Searches scholarly articles
- **Analysis Agent**: Analyzes data and statistics

### 3. Iterative Deepening
```
Initial Research → Identify Gaps → Generate Follow-ups → Research Again
 ↓ ↑
 CYCLE
```

### 4. Information Validation
- Cross-reference facts across sources
- Verify dates, statistics, claims
- Flag conflicting information
- Confidence scoring

### 5. Comprehensive Reports
- Executive summary
- Detailed findings per sub-question
- Source citations (MLA/APA style)
- Confidence ratings
- Knowledge gaps identified
- Recommendations for further research

## Use Cases

### 1. Market Research
**Input**: "Analyze the electric vehicle market in 2024"

**Process**:
- Market size and growth trends
- Key players and market share
- Technology developments
- Consumer adoption rates
- Regulatory environment
- Future projections

**Output**: 10-page market research report with 20+ citations

### 2. Competitive Analysis
**Input**: "Compare Claude AI vs GPT-4 capabilities"

**Process**:
- Technical specifications
- Performance benchmarks
- Pricing comparison
- Use case suitability
- User reviews and feedback
- Recent updates

**Output**: Comprehensive comparison with verified data

### 3. Academic Research
**Input**: "Recent developments in quantum computing"

**Process**:
- Literature review
- Key breakthroughs
- Leading researchers
- Current limitations
- Future directions

**Output**: Research summary with academic citations

## Project Structure

```
day-09-multi-agent-systems/
 README.md # This file
 lesson.html # Web-based lesson
 lesson.ipynb # Interactive tutorial
 instructions.md # Step-by-step guide
 backend/
 app.py # FastAPI server
 graph.py # Deep research graph
 agents/
 planner.py # Query decomposition
 web_search.py # Web search agent
 knowledge_base.py # KB retrieval
 validator.py # Fact validation
 synthesizer.py # Report generation
 citation_manager.py # Citation handling
 models.py # Pydantic models
 tools.py # Research tools
 requirements.txt
 frontend/
 app.py # Streamlit UI
 requirements.txt
 tests/
 test_planner.py # Planner tests
 test_research.py # Research tests
 test_integration.py # Full system tests
```

## Quick Start

```bash
# 1. Install dependencies
cd backend && pip install -r requirements.txt
cd ../frontend && pip install -r requirements.txt

# 2. Start backend
cd backend
python app.py # Runs on port 8000

# 3. Start frontend (new terminal)
cd frontend
streamlit run app.py # Runs on port 8501

# 4. Try a research query:
"What are the latest developments in renewable energy storage?"

# Watch the deep research process:
# 1. Planner decomposes into 5 sub-questions
# 2. Web search finds recent articles
# 3. Analysis agent processes data
# 4. Validator cross-checks facts
# 5. Follow-up questions generated
# 6. Deeper research conducted
# 7. Synthesizer creates comprehensive report
# 8. Citations added in APA format
```

## API Endpoints

- `POST /research` - Submit research question
- `GET /status/{research_id}` - Check research progress
- `GET /report/{research_id}` - Get final report
- `GET /sources/{research_id}` - Get source list
- `POST /refine/{research_id}` - Request deeper research

## Advanced Features

### 1. Research Depth Control

```python
# Shallow research (quick overview)
depth = "shallow" # 1-2 iterations, 3-5 sources

# Medium research (standard)
depth = "medium" # 2-3 iterations, 10-15 sources

# Deep research (comprehensive)
depth = "deep" # 3-5 iterations, 20+ sources
```

### 2. Source Quality Filtering

```python
# Academic sources only
sources = ["scholar.google.com", "arxiv.org", "pubmed"]

# News sources
sources = ["reuters.com", "bbc.com", "nytimes.com"]

# All sources
sources = "all"
```

### 3. Research Templates

```python
templates = {
 "market_analysis": {
 "sub_questions": [
 "Market size and growth",
 "Key players",
 "Trends",
 "Challenges",
 "Future outlook"
 ],
 "depth": "deep",
 "sources": ["business", "financial"]
 },
 "competitive_analysis": {
 "sub_questions": [
 "Product features",
 "Pricing",
 "Market position",
 "User reviews"
 ],
 "depth": "medium",
 "sources": ["reviews", "comparisons"]
 }
}
```

### 4. Real-Time Progress Updates

```python
# Stream research progress
for update in research_stream(question):
 print(f"[{update['agent']}] {update['status']}")
 # Output:
 # [Planner] Generated 5 sub-questions
 # [Web Search] Found 12 sources
 # [Validator] Verified 10/12 facts
 # [Synthesizer] Generating report...
```

## Research Workflow Example

### Question: "What is the current state of fusion energy research?"

**Step 1: Planning (Planner Agent)**
```
Sub-questions generated:
1. What are the main fusion reactor designs?
2. Recent breakthroughs in fusion research (2023-2024)
3. Leading fusion energy projects and organizations
4. Timeline to commercial fusion power
5. Challenges and limitations
```

**Step 2: Initial Research (Multi-Agent)**
```
Web Search Agent:
- Found 15 articles from 2024
- Extracted: ITER, NIF breakthrough, Commonwealth Fusion

Knowledge Base Agent:
- Retrieved: Fusion basics, reactor types

Academic Agent:
- Found 8 recent papers on fusion energy
```

**Step 3: Validation (Validator Agent)**
```
Cross-checking facts:
 NIF achieved net energy gain (Dec 2022) - VERIFIED
 ITER scheduled for 2025 - VERIFIED
 Commercial fusion by 2030 - CONFLICTING SOURCES
 Stellarator design advantages - VERIFIED
```

**Step 4: Follow-up Research**
```
Gaps identified:
- Need more info on private fusion companies
- Unclear on specific energy output metrics
- Missing cost analysis

Generated follow-up questions:
1. What are the energy output comparisons?
2. Who are the leading private fusion startups?
```

**Step 5: Deeper Research (Cycle)**
```
[Second iteration]
Web Search: Found data on Helion, TAE Technologies
Analysis: Processed energy output metrics
Validator: Verified new findings
```

**Step 6: Synthesis**
```
Final report generated:
- Executive Summary (200 words)
- Detailed Findings (2000 words)
 - Main reactor designs
 - Recent breakthroughs
 - Leading projects
 - Timeline analysis
 - Challenges
- Citations (20 sources)
- Confidence ratings
- Further research suggestions
```

## Advanced Patterns

### 1. Adaptive Depth

```python
def determine_research_depth(state: ResearchState) -> str:
 """Dynamically adjust research depth."""
 initial_results = state["initial_findings"]

 if len(initial_results) < 5:
 return "needs_deeper_research"
 elif has_conflicting_info(initial_results):
 return "needs_validation"
 elif quality_score(initial_results) > 0.8:
 return "sufficient"
 else:
 return "needs_more_sources"
```

### 2. Source Diversity

```python
# Ensure diverse perspectives
source_types = {
 "academic": 0.4, # 40% academic papers
 "news": 0.3, # 30% news articles
 "industry": 0.2, # 20% industry reports
 "social": 0.1 # 10% expert opinions
}
```

### 3. Knowledge Graph Construction

```python
# Build knowledge graph from research
entities = extract_entities(findings)
relationships = extract_relationships(findings)
knowledge_graph = construct_graph(entities, relationships)

# Use for deeper analysis
insights = analyze_graph(knowledge_graph)
```

## Testing

```bash
# Test query decomposition
pytest tests/test_planner.py -v

# Test research agents
pytest tests/test_research.py -v

# Test full research workflow
pytest tests/test_integration.py -v

# Test with real queries
python test_research.py --query "AI impact on education"
```

## Performance Metrics

Track research quality:
- **Source Count**: Number of unique sources
- **Validation Rate**: % of facts verified
- **Depth Score**: Number of research iterations
- **Citation Quality**: % from authoritative sources
- **Completeness**: % of sub-questions answered
- **Response Time**: Total research duration

## Production Considerations

### Scalability
- Parallel research agents for speed
- Caching for frequently researched topics
- Rate limiting for web searches
- Asynchronous processing

### Quality Control
- Source reputation scoring
- Fact-checking integration (e.g., Snopes, FactCheck.org)
- Human review for critical research
- Confidence thresholds

### Cost Optimization
- Smart caching to reduce API calls
- Batch processing for multiple queries
- Tiered pricing based on research depth
- Token usage tracking

## Resources

- [Web Search with LangChain](https://python.langchain.com/docs/integrations/tools/ddg)
- [Multi-Agent Research Patterns](https://arxiv.org/abs/2308.08155)
- [ReAct: Reasoning and Acting](https://arxiv.org/abs/2210.03629)
- [LangGraph Research Tutorials](https://langchain-ai.github.io/langgraph/)

---

**Ready to build a production-grade research system? Start with `lesson.html` or jump into `instructions.md`!**

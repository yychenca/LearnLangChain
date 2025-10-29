# Day 4 Project Instructions: Research Assistant Agent

**Estimated Time:** 30 minutes
**Difficulty:** Medium

## Overview

Today you'll build a multi-tool research assistant agent that can:
- Search for information (mocked)
- Perform calculations
- Get current dates/times
- Save and retrieve notes
- Autonomously decide which tools to use

This project teaches you the core concepts of agents and tool usage in LangChain.

---

## Prerequisites

1. Complete Day 1-3 lessons and projects
2. Understand basic LLM usage
3. Familiarity with function definitions

---

## Task Breakdown

### Task 1: Create Basic Tools (5 minutes)

**Objective:** Implement Calculator and DateTime tools

**What you need to do:**
1. Implement the `calculator()` function
 - Use `eval()` to evaluate mathematical expressions
 - Wrap in try/except for error handling
 - Return string result

2. Implement the `get_datetime()` function
 - Use `datetime.datetime.now()`
 - Format with `strftime('%Y-%m-%d %H:%M:%S')`
 - Return formatted string

3. Wrap both functions as `Tool` objects
 - Provide clear names
 - Write descriptive descriptions (helps agent choose when to use)

**Code template:**
```python
from langchain.agents import Tool
import datetime

def calculator(expression: str) -> str:
 try:
 result = eval(expression)
 return f"The result is: {result}"
 except Exception as e:
 return f"Error: {str(e)}"

calculator_tool = Tool(
 name="Calculator",
 func=calculator,
 description="Description here..."
)
```

**Common mistakes:**
- Forgetting try/except in calculator (will crash on invalid input)
- Vague tool descriptions (agent won't know when to use it)
- Not returning strings from functions

**Test:** Run the test cell - should output correct calculation and current time

---

### Task 2: Create Search Tool (8 minutes)

**Objective:** Build a mock search tool with predefined knowledge base

**What you need to do:**
1. Review the `KNOWLEDGE_BASE` dictionary
 - Add 2-3 more entries if desired
 - Format: `"keyword": "information"`

2. Implement `search_knowledge()` function
 - Convert query to lowercase for matching
 - Loop through `KNOWLEDGE_BASE.items()`
 - Check if keyword appears in query: `if keyword in query_lower:`
 - Return matching information
 - Return "No results found" if no match

3. Wrap as a Tool with descriptive name and description

**Code template:**
```python
def search_knowledge(query: str) -> str:
 query_lower = query.lower()

 for keyword, info in KNOWLEDGE_BASE.items():
 if keyword in query_lower:
 return f"Found information about '{keyword}': {info}"

 return f"No results found for '{query}'"

search_tool = Tool(
 name="Search",
 func=search_knowledge,
 description="Search for information..."
)
```

**Common mistakes:**
- Case-sensitive matching (use `.lower()`)
- Not checking if keyword exists before accessing
- Description doesn't mention it searches for information

**Test:** Run test cell - should find information about "LangChain" and "Python"

---

### Task 3: Create Note-Taking Tool (8 minutes)

**Objective:** Build a tool that can save and retrieve notes

**What you need to do:**
1. Implement `manage_notes()` function
 - Check if instruction starts with "save:" or "get:"
 - For "save:":
 - Split by ":" (max 2 splits): `instruction.split(":", 2)`
 - Extract key and content
 - Store in NOTES dict: `NOTES[key] = content`
 - For "get:":
 - Split by ":" to extract key
 - Check if key exists: `if key in NOTES:`
 - Return note content or "not found" message

2. Wrap as Tool with format instructions in description

**Code template:**
```python
NOTES = {}

def manage_notes(instruction: str) -> str:
 if instruction.lower().startswith("save:"):
 parts = instruction.split(":", 2)
 key = parts[1].strip()
 content = parts[2].strip()
 NOTES[key] = content
 return f"Note saved with key '{key}'"

 elif instruction.lower().startswith("get:"):
 parts = instruction.split(":", 1)
 key = parts[1].strip()
 if key in NOTES:
 return f"Note '{key}': {NOTES[key]}"
 else:
 return f"No note found with key '{key}'"
```

**Common mistakes:**
- Not using `split(":", 2)` for save (content might contain ":")
- Forgetting to strip whitespace from key/content
- Not checking if key exists before accessing

**Test:** Run test cell - should save and retrieve note successfully

---

### Task 4: Build the Research Agent (5 minutes)

**Objective:** Create an agent that can use all your tools

**What you need to do:**
1. Collect all tools in a list
 ```python
 tools = [calculator_tool, datetime_tool, search_tool, notes_tool]
 ```

2. Get ReAct prompt template
 - Try: `prompt = hub.pull("hwchase17/react")`
 - If fails, use fallback template provided

3. Create agent with `create_react_agent(llm, tools, prompt)`

4. Create AgentExecutor:
 - Set `verbose=True` to see reasoning
 - Set `handle_parsing_errors=True` for graceful errors
 - Set `max_iterations=5` to prevent infinite loops

**Code template:**
```python
from langchain.agents import create_react_agent, AgentExecutor

def create_research_agent():
 tools = [calculator_tool, datetime_tool, search_tool, notes_tool]

 try:
 prompt = hub.pull("hwchase17/react")
 except:
 # Use fallback template from project
 pass

 agent = create_react_agent(llm, tools, prompt)

 executor = AgentExecutor(
 agent=agent,
 tools=tools,
 verbose=True,
 handle_parsing_errors=True,
 max_iterations=5
 )

 return executor
```

**Common mistakes:**
- Forgetting to include all tools in list
- Not handling hub.pull() failure
- Missing verbose=True (won't see agent reasoning)

**Test:** Run test cell - should print "[OK] Research agent created"

---

### Task 5: Test the Research Agent (4 minutes)

**Objective:** Test agent with various queries

**What you need to do:**
1. Use provided test queries (or add your own)
2. For each query:
 - Call `agent.invoke({"input": query})`
 - Print result["output"]
 - Watch the agent's reasoning process (verbose output)

**Code template:**
```python
test_queries = [
 "What is LangChain and what's the current date?",
 "Calculate 25% of 400",
 # Add more...
]

for query in test_queries:
 print(f"Query: {query}")
 result = research_agent.invoke({"input": query})
 print("Answer:", result["output"])
```

**What to observe:**
- Agent's thought process (Thought → Action → Observation)
- How it chooses appropriate tools
- Multi-step reasoning for complex queries
- Error handling for invalid inputs

**Common mistakes:**
- Not wrapping invoke in try/except
- Not accessing result["output"] (will print entire dict)
- Expecting instant response (agents take longer than simple chains)

---

## Understanding Agent Behavior

### The ReAct Pattern

Your agent follows this pattern:

```
Question: User's question
Thought: What should I do?
Action: Choose a tool
Action Input: Input for the tool
Observation: Tool result
Thought: What's next?
... (repeat until done)
Final Answer: Complete response
```

### Example Agent Reasoning

**Query:** "What is LangChain and what's the current date?"

**Expected flow:**
1. **Thought:** "I need to search for LangChain and get the current date"
2. **Action:** Search
3. **Action Input:** "LangChain"
4. **Observation:** "LangChain is a framework..."
5. **Thought:** "Now I need to get the date"
6. **Action:** DateTime
7. **Action Input:** ""
8. **Observation:** "Current date: 2024-01-15..."
9. **Thought:** "I have all the information"
10. **Final Answer:** "LangChain is... and today's date is..."

---

## Common Issues & Solutions

### Issue 1: Agent keeps using wrong tool

**Symptoms:**
- Uses Calculator for search queries
- Uses Search for math problems

**Solution:**
- Improve tool descriptions
- Be more specific about when to use each tool
- Add examples in description: "Input should be like '25 + 75'"

### Issue 2: Agent gets stuck in loop

**Symptoms:**
- Hits max_iterations limit
- Repeats same action

**Solution:**
- Check tool error messages are clear
- Ensure tools return string results
- Verify tool descriptions match actual functionality

### Issue 3: Parsing errors

**Symptoms:**
- "Could not parse LLM output"
- Agent crashes mid-execution

**Solution:**
- Already handled with `handle_parsing_errors=True`
- If persists, check prompt template is correct
- Try different LLM provider (some handle ReAct better)

### Issue 4: Notes tool format errors

**Symptoms:**
- "Error: Use format 'save: key: content'"

**Solution:**
- Agent isn't using correct format
- Improve tool description with explicit example:
 ```
 "To save: 'save: mykey: my content here'. To get: 'get: mykey'"
 ```

---

## Validation Tests

Run the validation cell to check:

1. Calculator tool works
2. DateTime tool works
3. Search tool works
4. Notes tool saves/retrieves
5. Research agent created

All tests should pass. If any fail, review that section.

---

## Extension Challenges

### Challenge 1: Real Web Search (Easy)
Replace mock search with real DuckDuckGo search:

```python
pip install duckduckgo-search

from duckduckgo_search import DDGS

def real_search(query: str) -> str:
 results = DDGS().text(query, max_results=3)
 return str(results)
```

### Challenge 2: File Operations (Medium)
Add tools to read and write files:

```python
def read_file(path: str) -> str:
 try:
 with open(path, 'r') as f:
 return f.read()
 except Exception as e:
 return f"Error: {e}"

read_tool = Tool(
 name="ReadFile",
 func=read_file,
 description="Read contents of a file. Input should be file path."
)
```

### Challenge 3: Weather API (Medium)
Integrate real weather data:

```python
import requests

def get_weather(city: str) -> str:
 # Use OpenWeatherMap or similar API
 url = f"https://api.openweathermap.org/data/2.5/weather?q={city}&appid={API_KEY}"
 response = requests.get(url)
 data = response.json()
 return f"Weather in {city}: {data['weather'][0]['description']}"
```

### Challenge 4: Multiple Agents (Hard)
Create specialized agents and a coordinator:

```python
# Research agent (current)
# Writing agent (for content creation)
# Analysis agent (for data analysis)
# Coordinator agent (decides which specialist to use)
```

### Challenge 5: Persistent Memory (Hard)
Save NOTES to database or file:

```python
import json

def save_notes_to_file():
 with open('notes.json', 'w') as f:
 json.dump(NOTES, f)

def load_notes_from_file():
 try:
 with open('notes.json', 'r') as f:
 return json.load(f)
 except:
 return {}

NOTES = load_notes_from_file()
```

---

## Key Takeaways

1. **Tools are just functions** - Any Python function can become a tool
2. **Descriptions matter** - Agent uses descriptions to choose tools
3. **ReAct pattern** - Think → Act → Observe → Repeat
4. **Error handling is critical** - Tools should never crash
5. **Agents are powerful but slower** - Multiple LLM calls per query
6. **Testing is important** - Always test tools individually first

---

## Next Steps

1. Complete Day 4 project
2. Experiment with different tool combinations
3. Try extension challenges
4. Move to **Day 5: RAG & Vector Stores** to learn how to give agents access to large knowledge bases

---

## Need Help?

**Stuck on Task 1-2?** Review `lesson.ipynb` parts 1-3
**Stuck on Task 3?** String manipulation - use `.split()` and `.strip()`
**Stuck on Task 4?** Check imports are correct
**Stuck on Task 5?** Make sure agent was created successfully

**Still stuck?** Check `project_solution.ipynb` for complete implementations

---

## Debugging Tips

### Enable verbose output:
```python
agent_executor = AgentExecutor(
 agent=agent,
 tools=tools,
 verbose=True # This is key!
)
```

### Test tools directly:
```python
# Before giving tool to agent, test it:
print(calculator_tool.func("10 + 5"))
print(search_tool.func("python"))
```

### Check tool descriptions:
```python
for tool in tools:
 print(f"{tool.name}: {tool.description}")
```

### Use return_intermediate_steps:
```python
agent_executor = AgentExecutor(
 agent=agent,
 tools=tools,
 return_intermediate_steps=True # See all steps
)

result = agent_executor.invoke({"input": "test"})
print(result["intermediate_steps"])
```

---

Good luck building your research assistant agent!

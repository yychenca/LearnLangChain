# Day 3: Memory & Conversation - Instructions

## Quick Guide

**Task 1 (5 min):** Create basic chatbot with `ConversationBufferMemory()`
**Task 2 (7 min):** Build personal assistant with custom system prompt
**Task 3 (5 min):** Implement `ConversationBufferWindowMemory(k=3)`
**Task 4 (8 min):** Create `ChatSession` class with methods
**Task 5 (5 min):** Build task-oriented assistant

## Key Patterns

### Basic Memory Setup:
```python
memory = ConversationBufferMemory()
chatbot = ConversationChain(llm=llm, memory=memory)
```

### Custom Prompt with Memory:
```python
prompt = ChatPromptTemplate.from_messages([
    ("system", "Your system prompt"),
    MessagesPlaceholder(variable_name="history"),
    ("human", "{input}")
])
memory = ConversationBufferMemory(return_messages=True)
```

### Window Memory:
```python
memory = ConversationBufferWindowMemory(k=5)  # Keep last 5 exchanges
```

##Common Issues

**Memory not working:** Ensure `return_messages=True` when using custom prompts
**Token limits:** Use window memory for long conversations
**Clearing memory:** Call `memory.clear()` to reset

Compare with `project_solution.ipynb` for complete implementations.

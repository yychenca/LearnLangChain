# LangChain & LangGraph 10-Day Learning Course

Master LangChain and LangGraph through hands-on projects and interactive learning in just 10 hours.

## Course Overview

This comprehensive course takes you from LangChain fundamentals to building production-ready multi-agent systems with LangGraph. Each day includes 30 minutes of learning + 30 minutes of hands-on practice.

### What You'll Build

- **Days 1-6:** LangChain fundamentals through Jupyter notebooks
- **Days 7-10:** Full-stack applications with LangGraph, FastAPI, and Streamlit

### Learning Outcomes

By the end of this course, you will:
- Master LangChain's core components (prompts, chains, agents, RAG)
- Build stateful conversational AI systems
- Implement multi-agent architectures
- Create production-ready applications with human-in-the-loop workflows
- Understand best practices for LLM application development

## Course Curriculum

### **Week 1: LangChain Fundamentals** (Days 1-6)

| Day | Topic | Skills |
|-----|-------|--------|
| **Day 1** | Prompts & Basic LLM Calls | Prompt templates, chat models, output parsing |
| **Day 2** | Chains & LCEL | LangChain Expression Language, chain composition |
| **Day 3** | Memory & Conversation | Conversation buffers, message history, context management |
| **Day 4** | Agents & Tools | Agent types, tool integration, ReAct pattern |
| **Day 5** | RAG & Vector Stores | Embeddings, vector databases, retrieval chains |
| **Day 6** | Advanced RAG | Query rewriting, re-ranking, hybrid search |

### **Week 2: LangGraph Applications** (Days 7-10)

| Day | Topic | Project |
|-----|-------|---------|
| **Day 7** | LangGraph Basics | Stateful Chatbot with Streamlit |
| **Day 8** | Conditional Routing & Cycles | Customer Support Router |
| **Day 9** | Multi-Agent Systems | Research Assistant (3-agent system) |
| **Day 10** | Human-in-the-Loop | Content Approval Workflow |

## Getting Started

### Prerequisites

- **Python Knowledge:** Functions, classes, decorators
- **Basic Async/Await:** For Days 7-10
- **API Familiarity:** REST, JSON basics
- **Command Line:** Basic terminal/command prompt usage

### Step 1: Clone the Repository

```bash
git clone <repository-url>
cd LearnLangChain
```

### Step 2: Create Conda Environment

```bash
# Create the environment
conda env create -f environment.yml

# Activate the environment
conda activate langchain-course
```

### Step 3: Choose Your LLM Provider

**This course is vendor-independent!** You can use any of these LLM providers:

| Provider | Cost | Setup Difficulty | Best For |
|----------|------|------------------|----------|
| **OpenAI** | Paid ($) | Easy | Most reliable, well-documented |
| **Google Gemini** | Free tier | Easy | Budget-conscious learners |
| **Groq** | Free tier | Easy | Fast inference, experimenting |
| **Ollama** | Free (local) | Medium | Privacy, offline work, no API costs |
| **Anthropic** | Paid ($$) | Easy | Advanced reasoning tasks |

### Step 4: Configure Your Provider

1. Copy the example environment file:
 ```bash
 cp .env.example .env
 ```

2. Edit `.env` and set your chosen provider:

 **Option A: OpenAI (Recommended for beginners)**
 ```bash
 LLM_PROVIDER=openai
 MODEL_NAME=gpt-4o-mini
 OPENAI_API_KEY=sk-your-key-here
 ```
 Get key from: https://platform.openai.com/api-keys

 **Option B: Google Gemini (Free tier available)**
 ```bash
 LLM_PROVIDER=google
 MODEL_NAME=gemini-1.5-flash
 GOOGLE_API_KEY=your-key-here
 ```
 Get key from: https://makersuite.google.com/app/apikey

 **Option C: Groq (Fast, free tier)**
 ```bash
 LLM_PROVIDER=groq
 MODEL_NAME=llama-3.1-70b-versatile
 GROQ_API_KEY=gsk-your-key-here
 ```
 Get key from: https://console.groq.com/

 **Option D: Ollama (100% Local & Free)**
 ```bash
 # Install Ollama first: https://ollama.com/
 # Pull a model: ollama pull llama3.2
 LLM_PROVIDER=ollama
 MODEL_NAME=llama3.2
 # No API key needed!
 ```

 **Option E: Anthropic Claude**
 ```bash
 LLM_PROVIDER=anthropic
 MODEL_NAME=claude-3-5-haiku-20241022
 ANTHROPIC_API_KEY=sk-ant-your-key-here
 ```
 Get key from: https://console.anthropic.com/

3. **Optional API Keys** (for specific lessons):
 - **Tavily** (Day 4 - Web Search): https://tavily.com
 - **LangSmith** (Debugging/Tracing): https://smith.langchain.com

4. **Cost Estimate:**
 - OpenAI: $2-5 for all exercises
 - Anthropic: $3-6 for all exercises
 - Google/Groq: Free tier sufficient
 - Ollama: $0 (runs locally)

### Step 5: Verify Setup

```bash
# Test your environment and LLM configuration
python llm_config.py

# If successful, you should see your provider info and a test response
```

## How to Use This Course

### For Days 1-6 (Notebooks)

1. **Read the lesson:** Open `day-XX-topic/lesson.html` in your browser
2. **Follow the tutorial:** Open `lesson.ipynb` in Jupyter
3. **Complete the project:** Work through `project.ipynb` with TODO markers
4. **Check your solution:** Compare with `project_solution.ipynb`
5. **Read instructions:** `instructions.md` has hints and debugging tips

```bash
# Start Jupyter
cd day-01-prompts-and-basic-llm-calls
jupyter notebook
```

### For Days 7-10 (Full-Stack Projects)

1. **Read the lesson:** Open `lesson.html` for concepts
2. **Review examples:** Check `lesson.ipynb` for code examples
3. **Read project instructions:** `project/README.md` and `instructions.md`
4. **Start the backend:**
 ```bash
 cd day-XX-topic/project/backend
 uvicorn main:app --reload --port 8000
 ```
5. **Start the frontend:**
 ```bash
 cd day-XX-topic/project/frontend
 streamlit run app.py
 ```
6. **Run tests:**
 ```bash
 cd day-XX-topic/project
 pytest tests/ -v --cov
 ```

## Troubleshooting

### Environment Issues

**Problem:** `conda env create` fails
```bash
# Solution: Update conda first
conda update conda
conda env create -f environment.yml
```

**Problem:** Import errors after installation
```bash
# Solution: Ensure correct environment is activated
conda activate langchain-course
which python # Should point to conda env
```

### API Key & Provider Issues

**Problem:** "Invalid API key" errors
- Verify `.env` file is in the correct directory (project root)
- Check for extra spaces or quotes around API keys
- Ensure API key is active on the provider's dashboard
- Run `python llm_config.py` to test your configuration

**Problem:** "Provider not supported" errors
- Check `LLM_PROVIDER` spelling in `.env` (must be lowercase)
- Supported: openai, anthropic, google, ollama, groq
- Make sure you ran `conda env update -f environment.yml` to install provider packages

**Problem:** Rate limit errors
- **OpenAI:** Switch to gpt-4o-mini or gpt-3.5-turbo
- **Anthropic:** Switch to claude-3-5-haiku
- **Google/Groq:** Usually generous free tiers
- **Ollama:** No rate limits (runs locally!)

**Problem:** Ollama connection errors
- Ensure Ollama is installed: https://ollama.com/
- Start Ollama service: `ollama serve`
- Pull the model: `ollama pull llama3.2`
- Verify it's running: `ollama list`

### Platform-Specific Issues

**Windows:**
- Use forward slashes in paths: `cd day-01/project`
- Run Streamlit with: `python -m streamlit run app.py`

**macOS (M1/M2):**
- Some packages may need Rosetta: `arch -x86_64 conda env create -f environment.yml`
- Use `faiss-cpu` (included) instead of `faiss-gpu`

**Linux:**
- Ensure `libgomp1` is installed: `sudo apt-get install libgomp1`

## Tips for Success

1. **Practice Daily:** Consistency is key - even 30 minutes helps
2. **Experiment:** Modify examples to deepen understanding
3. **Read Errors:** Error messages contain valuable debugging information
4. **Use Documentation:** Link to official docs provided in each lesson
5. **Join Community:** Ask questions in LangChain Discord or GitHub discussions
6. **Track Costs:** Monitor your API usage to avoid surprises

## Progress Tracking

Create a progress file to track your learning:

```bash
# Create progress tracker
touch progress.md
```

Example format:
```markdown
- [x] Day 1: Prompts & Basic LLM Calls
- [x] Day 2: Chains & LCEL
- [ ] Day 3: Memory & Conversation
...
```

## Testing Your Knowledge

Each day includes:
- **Conceptual Questions:** Test understanding of core concepts
- **Coding Exercises:** Hands-on TODO markers to implement
- **Extension Challenges:** Optional advanced exercises
- **Self-Assessment:** Rubrics to evaluate your work

## Additional Resources

### Official Documentation
- [LangChain Docs](https://python.langchain.com/docs/get_started/introduction)
- [LangGraph Docs](https://langchain-ai.github.io/langgraph/)
- [LangSmith Docs](https://docs.smith.langchain.com/)

### Community
- [LangChain Discord](https://discord.gg/langchain)
- [GitHub Discussions](https://github.com/langchain-ai/langchain/discussions)
- [LangChain Blog](https://blog.langchain.dev/)

### Going Further
After completing this course:
- Build your own project using these patterns
- Contribute to LangChain/LangGraph open source
- Explore advanced topics: streaming, async agents, custom tools
- Learn about LangServe for deploying applications

## Course Completion

After finishing all 10 days:
1. Review your projects and notes
2. Build a capstone project combining multiple concepts
3. Share your learnings with the community
4. Consider contributing back to this course

## Course Structure

```
LearnLangChain/
 environment.yml # Conda environment
 .env.example # API key template
 README.md # This file
 requirements.md # Course requirements doc

 day-01-prompts-and-basic-llm-calls/
 lesson.html # Learning guide
 lesson.ipynb # Tutorial notebook
 project.ipynb # Exercise with TODOs
 project_solution.ipynb # Complete solution
 instructions.md # Setup & hints

 day-02-chains-and-lcel/
 ...

 day-07-langgraph-basics/
 lesson.html
 lesson.ipynb
 project/
 README.md
 frontend/ # Streamlit app
 backend/ # FastAPI + LangGraph
 tests/ # pytest tests
 requirements.txt
 .env.example
 solution/ # Complete implementation
 instructions.md

 ...
```

## Contributing

Found a bug or have a suggestion? Contributions are welcome!

1. Fork the repository
2. Create a feature branch
3. Make your improvements
4. Submit a pull request

## License

This course is provided for educational purposes. Please respect API usage terms and rate limits.

## Acknowledgments

Built with:
- [LangChain](https://github.com/langchain-ai/langchain)
- [LangGraph](https://github.com/langchain-ai/langgraph)
- [OpenAI API](https://openai.com/)
- [Streamlit](https://streamlit.io/)
- [FastAPI](https://fastapi.tiangolo.com/)

---

**Ready to start?** Head to [Day 1: Prompts & Basic LLM Calls](day-01-prompts-and-basic-llm-calls/)

**Estimated Total Time:** 10 hours (1 hour per day)
**Estimated API Cost:** $2-5 USD

**Last Updated:** October 26, 2025

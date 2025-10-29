# Day 5 Project Instructions: Document Q&A System

**Estimated Time:** 30 minutes
**Difficulty:** Medium

## Overview

Today you'll build a complete RAG (Retrieval-Augmented Generation) system that can answer questions about a knowledge base by:
- Splitting documents into chunks
- Creating embeddings and storing in a vector database
- Retrieving relevant information for queries
- Generating accurate answers with source citations

This is one of the most practical and widely-used LangChain patterns.

---

## Prerequisites

1. Complete Days 1-4 lessons and projects
2. Understand basic chains and agents
3. Familiarity with document processing

---

## Task Breakdown

### Task 1: Document Splitting (6 minutes)

**Objective:** Split the knowledge base into chunks suitable for embedding

**What you need to do:**
1. Create a `RecursiveCharacterTextSplitter`
 - Set `chunk_size` to 800 characters
 - Set `chunk_overlap` to 150 characters
 - Use separators: `["\n\n", "\n", ". ", " ", ""]`

2. Use `splitter.create_documents([text])` to create Document objects

3. Add metadata to track source:
 ```python
 chunks = splitter.create_documents(
 [text],
 metadatas=[{"source": "knowledge_base"}]
 )
 ```

**Code template:**
```python
from langchain.text_splitter import RecursiveCharacterTextSplitter

def create_document_chunks(text: str) -> list:
 text_splitter = RecursiveCharacterTextSplitter(
 chunk_size=800,
 chunk_overlap=150,
 separators=["\n\n", "\n", ". ", " ", ""]
 )

 chunks = text_splitter.create_documents(
 [text],
 metadatas=[{"source": "best_practices"}]
 )

 return chunks
```

**Why these parameters?**
- **chunk_size=800**: Good balance between context and precision
- **chunk_overlap=150**: Ensures context isn't lost at boundaries
- **Separators**: Split at natural boundaries (paragraphs > sentences > words)

**Common mistakes:**
- Too small chunks (< 200 chars) = not enough context
- Too large chunks (> 1500 chars) = less precise retrieval
- No overlap = context lost between chunks
- Wrong separator order = awkward splits

**Test:** Should create 5-10 chunks from the knowledge base

---

### Task 2: Create Vector Store (7 minutes)

**Objective:** Create embeddings and store in a searchable vector database

**What you need to do:**
1. Create an embeddings model:
 ```python
 from langchain.embeddings import OpenAIEmbeddings
 embeddings = OpenAIEmbeddings()
 ```

2. Create vector store from documents:
 ```python
 from langchain.vectorstores import Chroma

 vectorstore = Chroma.from_documents(
 documents=chunks,
 embedding=embeddings,
 collection_name="my_collection"
 )
 ```

3. Optionally add `persist_directory="./chroma_db"` to save to disk

**Code template:**
```python
def create_vector_store(documents: list) -> Chroma:
 embeddings = OpenAIEmbeddings()

 vectorstore = Chroma.from_documents(
 documents=documents,
 embedding=embeddings,
 collection_name="dev_best_practices"
 )

 return vectorstore
```

**What happens under the hood:**
1. Each document chunk is converted to a vector (embedding)
2. Vectors are stored in Chroma database
3. Database is indexed for fast similarity search

**Common mistakes:**
- Not importing embeddings model
- Wrong embedding model type (must match later queries)
- Forgetting to pass documents parameter
- Collection name conflicts (if running multiple times)

**Test:** Run `vectorstore.similarity_search("test", k=1)` - should return results

---

### Task 3: Implement Similarity Search (5 minutes)

**Objective:** Search for relevant documents given a query

**What you need to do:**
1. Use `vectorstore.similarity_search(query, k=N)` to find top N results

2. Display results clearly:
 ```python
 results = vectorstore.similarity_search(query, k=3)
 for doc in results:
 print(doc.page_content)
 print(doc.metadata)
 ```

3. Optionally use `similarity_search_with_score()` to see similarity scores

**Code template:**
```python
def search_documents(vectorstore: Chroma, query: str, k: int = 3) -> list:
 results = vectorstore.similarity_search(query, k=k)
 return results

# Test
results = search_documents(vectorstore, "How to write commits?", k=2)
for i, doc in enumerate(results, 1):
 print(f"Result {i}: {doc.page_content[:100]}...")
```

**How similarity search works:**
1. Query is converted to vector (embedding)
2. Vector store compares query vector to all document vectors
3. Returns documents with most similar vectors (closest in vector space)
4. Similarity measured by cosine similarity or L2 distance

**Common mistakes:**
- Setting k too low (k=1) = missing relevant context
- Setting k too high (k=20) = too much irrelevant info
- Not handling empty results
- Printing entire documents (use [:100] to truncate)

**Test:** Search queries should return relevant chunks

---

### Task 4: Build Q&A Chain (6 minutes)

**Objective:** Create a chain that retrieves documents and generates answers

**What you need to do:**
1. Create a retriever from vector store:
 ```python
 retriever = vectorstore.as_retriever(search_kwargs={"k": 3})
 ```

2. Create RetrievalQA chain:
 ```python
 from langchain.chains import RetrievalQA

 qa_chain = RetrievalQA.from_chain_type(
 llm=llm,
 chain_type="stuff",
 retriever=retriever,
 return_source_documents=True
 )
 ```

3. Test with a question:
 ```python
 result = qa_chain({"query": "What is TDD?"})
 print(result["result"]) # Answer
 print(result["source_documents"]) # Sources
 ```

**Code template:**
```python
def create_qa_chain(vectorstore: Chroma):
 retriever = vectorstore.as_retriever(
 search_kwargs={"k": 3}
 )

 qa_chain = RetrievalQA.from_chain_type(
 llm=llm,
 chain_type="stuff",
 retriever=retriever,
 return_source_documents=True
 )

 return qa_chain
```

**Chain types explained:**
- **"stuff"**: Put all docs into prompt (default, works for most cases)
- **"map_reduce"**: Process docs separately, then combine (for many docs)
- **"refine"**: Iteratively refine answer with each doc (most expensive)
- **"map_rerank"**: Score each answer, return best one

**Common mistakes:**
- Using wrong chain type (start with "stuff")
- Not setting return_source_documents=True
- k too low or too high
- Not handling retriever creation properly

**Test:** Should answer questions based on document content

---

### Task 5: Complete Q&A System with Sources (6 minutes)

**Objective:** Build a complete function that answers questions and cites sources

**What you need to do:**
1. Create a function that:
 - Takes a question as input
 - Calls the Q&A chain
 - Extracts answer and sources
 - Formats and returns both

2. Handle errors gracefully with try/except

3. Test with multiple questions

**Code template:**
```python
def ask_question(qa_chain, question: str) -> dict:
 try:
 result = qa_chain({"query": question})

 answer = result["result"]
 source_docs = result.get("source_documents", [])
 sources = [doc.page_content for doc in source_docs]

 return {
 "answer": answer,
 "sources": sources
 }
 except Exception as e:
 return {
 "answer": f"Error: {str(e)}",
 "sources": []
 }

# Test
questions = [
 "What makes a good commit message?",
 "What is the test pyramid?",
 "What should be in a README?"
]

for question in questions:
 result = ask_question(qa_chain, question)
 print(f"Q: {question}")
 print(f"A: {result['answer']}")
 print(f"Sources: {len(result['sources'])} documents used\n")
```

**What to display:**
- Question
- Complete answer
- Source excerpts (first 100 chars of each)
- Optionally: confidence scores, metadata

**Common mistakes:**
- Not accessing result["result"] for answer
- Not extracting source_documents
- Not handling missing sources
- Printing too much source content

**Test:** Should answer all questions with relevant sources

---

## Understanding the RAG Pipeline

### The Complete Flow:

```
User Question
 ↓
Convert to Embedding (vector)
 ↓
Search Vector Store (similarity search)
 ↓
Retrieve Top K Documents (e.g., k=3)
 ↓
Combine: Question + Retrieved Context
 ↓
Send to LLM
 ↓
Generate Answer based on Context
 ↓
Return: Answer + Source Documents
```

### Example Walkthrough:

**Query:** "What is the test pyramid?"

**Step 1:** Convert query to embedding
- Query → [0.123, -0.456, 0.789, ...] (1536 dimensions)

**Step 2:** Find similar document chunks
- Compare query vector to all document vectors
- Find top 3 most similar

**Step 3:** Retrieved documents might be:
1. "Test Pyramid: Most tests should be unit tests, fewer integration tests..."
2. "Unit Tests: Test individual functions or classes in isolation..."
3. "Integration Tests: Test how components work together..."

**Step 4:** Create prompt for LLM:
```
Context:
[3 retrieved documents]

Question: What is the test pyramid?

Answer based on the context above:
```

**Step 5:** LLM generates answer using retrieved context

**Step 6:** Return answer + source documents for attribution

---

## Common Issues & Solutions

### Issue 1: "No results found" or poor search results

**Symptoms:**
- Search returns empty results
- Results not relevant to query

**Solutions:**
- Check embeddings are created properly
- Verify vector store has documents: `vectorstore._collection.count()`
- Try different query phrasing
- Increase k value
- Check chunk size (might be too large/small)

### Issue 2: "Rate limit exceeded" error

**Symptoms:**
- Error when creating embeddings
- Too many API calls

**Solutions:**
- Use smaller chunk size (fewer chunks = fewer embeddings)
- Add delays between API calls
- Switch to local embeddings (HuggingFaceEmbeddings)
- Use persistent vector store to avoid re-embedding

### Issue 3: Answers not using retrieved context

**Symptoms:**
- LLM gives generic answers
- Ignores retrieved documents

**Solutions:**
- Check return_source_documents=True is set
- Verify documents are actually retrieved (print them)
- Try different chain_type
- Improve prompt template to emphasize using context

### Issue 4: Out of memory or slow performance

**Symptoms:**
- Program crashes
- Very slow processing

**Solutions:**
- Reduce chunk_size
- Reduce k (retrieve fewer documents)
- Use "map_reduce" chain type for large documents
- Consider using FAISS instead of Chroma for large datasets

### Issue 5: Chunking breaks important content

**Symptoms:**
- Answers incomplete
- Context lost between chunks

**Solutions:**
- Increase chunk_overlap (try 200-300)
- Adjust separators to split at better boundaries
- Try different chunk_size
- Consider semantic chunking instead

---

## Validation Tests

Run the validation cell to check:

1. Document chunks created (should have 5-10 chunks)
2. Vector store created and searchable
3. Search function returns relevant results
4. Q&A chain answers questions
5. Source attribution works

All tests should pass. If any fail, review that section.

---

## Extension Challenges

### Challenge 1: Load from Files (Easy)
Load documents from actual files:

```python
from langchain.document_loaders import TextLoader, DirectoryLoader

loader = DirectoryLoader(
 "docs/",
 glob="**/*.txt",
 loader_cls=TextLoader
)
documents = loader.load()
```

### Challenge 2: Persistent Storage (Easy)
Save vector store to disk:

```python
vectorstore = Chroma.from_documents(
 documents=chunks,
 embedding=embeddings,
 persist_directory="./chroma_db"
)

# Later, load existing store
vectorstore = Chroma(
 persist_directory="./chroma_db",
 embedding_function=embeddings
)
```

### Challenge 3: Metadata Filtering (Medium)
Add rich metadata and filter searches:

```python
doc = Document(
 page_content="...",
 metadata={"topic": "testing", "difficulty": "beginner"}
)

# Search with filter
results = vectorstore.similarity_search(
 "testing",
 k=5,
 filter={"difficulty": "beginner"}
)
```

### Challenge 4: Conversational RAG (Medium)
Add memory for follow-up questions:

```python
from langchain.chains import ConversationalRetrievalChain
from langchain.memory import ConversationBufferMemory

memory = ConversationBufferMemory(
 memory_key="chat_history",
 return_messages=True
)

conversational_qa = ConversationalRetrievalChain.from_llm(
 llm=llm,
 retriever=vectorstore.as_retriever(),
 memory=memory
)

# Now can ask follow-up questions!
```

### Challenge 5: Hybrid Search (Hard)
Combine semantic search with keyword search:

```python
from langchain.retrievers import BM25Retriever, EnsembleRetriever

# Keyword search
bm25_retriever = BM25Retriever.from_documents(chunks)

# Semantic search
vector_retriever = vectorstore.as_retriever()

# Combine both
ensemble_retriever = EnsembleRetriever(
 retrievers=[bm25_retriever, vector_retriever],
 weights=[0.5, 0.5]
)
```

### Challenge 6: Answer Evaluation (Hard)
Evaluate answer quality:

```python
from langchain.evaluation import QAEvalChain

# Create test Q&A pairs
examples = [
 {"query": "What is TDD?", "answer": "Test-Driven Development..."},
 # More examples
]

# Evaluate
eval_chain = QAEvalChain.from_llm(llm)
graded_outputs = eval_chain.evaluate(
 examples,
 predictions
)
```

---

## Key Takeaways

1. **RAG = Retrieval + Generation** - Find relevant info, then generate answer
2. **Embeddings capture meaning** - Similar text → similar vectors
3. **Chunk size matters** - 500-1000 chars is usually good
4. **Overlap preserves context** - 100-200 chars overlap prevents loss
5. **k value is critical** - 3-5 documents balances context and noise
6. **Source attribution is powerful** - Users trust answers they can verify

---

## Next Steps

1. Complete Day 5 project
2. Experiment with different chunk sizes and k values
3. Try extension challenges
4. Move to **Day 6: Advanced RAG Techniques** for:
 - Query rewriting and expansion
 - Re-ranking strategies
 - Hybrid search patterns
 - Parent-child document relationships

---

## Need Help?

**Stuck on Task 1-2?** Review `lesson.ipynb` parts 1-4
**Stuck on Task 3?** Check vector store is created: `vectorstore._collection.count()`
**Stuck on Task 4?** Verify retriever works: `retriever.get_relevant_documents("test")`
**Stuck on Task 5?** Make sure qa_chain returns dict with "result" key

**Still stuck?** Check `project_solution.ipynb` for complete implementations

---

## Debugging Tips

### Check vector store contents:
```python
# How many documents?
vectorstore._collection.count()

# Test search
vectorstore.similarity_search("test query", k=1)
```

### Check retrieved documents:
```python
# See what's being retrieved
retriever = vectorstore.as_retriever(search_kwargs={"k": 3})
docs = retriever.get_relevant_documents("your query")
for doc in docs:
 print(doc.page_content)
```

### Check Q&A chain result structure:
```python
result = qa_chain({"query": "test"})
print(result.keys()) # Should show: dict_keys(['query', 'result', 'source_documents'])
```

### Test embeddings:
```python
# Verify embeddings work
vector = embeddings.embed_query("test")
print(f"Vector dimensions: {len(vector)}") # Should be 1536 for OpenAI
```

---

Good luck building your RAG system! This is one of the most practical LangChain patterns you'll use.

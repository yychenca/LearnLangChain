# Day 6 Project Instructions: Advanced RAG System

**Estimated Time:** 30 minutes
**Difficulty:** Medium-Hard

## Overview

Today you'll build a production-quality advanced RAG system that significantly outperforms basic retrieval. You'll implement:
- Query transformation for better search terms
- Multi-query retrieval for comprehensive results
- Hybrid search combining semantic and keyword matching
- Re-ranking for precision
- Complete integrated pipeline

This represents state-of-the-art RAG techniques used in production systems.

---

## Prerequisites

1. Complete Days 1-5 lessons and projects
2. Understand basic RAG from Day 5
3. Comfortable with chains and prompts

---

## Task Breakdown

### Task 1: Query Transformation (6 minutes)

**Objective:** Transform vague user queries into specific, searchable queries

**What you need to do:**
1. Create a `PromptTemplate` that instructs the LLM to rewrite queries
2. Make the prompt ask for more specific, detailed versions
3. Chain: `prompt | llm | StrOutputParser()`
4. Test with vague queries like "python stuff" or "async code"

**Code template:**
```python
def transform_query(query: str) -> str:
 transform_prompt = PromptTemplate(
 template="""Rewrite this query to be more specific and searchable:

Query: {query}

Rewritten query:""",
 input_variables=["query"]
 )

 chain = transform_prompt | llm | StrOutputParser()
 return chain.invoke({"query": query}).strip()
```

**Why this works:**
- "python" → "Python programming language features and use cases"
- "async" → "asynchronous programming patterns and async/await syntax"
- More specific queries → better retrieval results

**Common mistakes:**
- Prompt too vague (LLM won't improve query)
- Not stripping whitespace from response
- Forgetting to return the transformed string

**Test:** Transform "python basics" should expand to something like "Python programming fundamentals for beginners"

---

### Task 2: Multi-Query Retrieval (8 minutes)

**Objective:** Generate multiple query variations and retrieve from all

**What you need to do:**
1. Create prompt to generate 3 query variations
2. Parse variations from LLM response (numbered list)
3. Search with original + all variations
4. Deduplicate results (same doc might appear multiple times)
5. Return unique documents

**Code template:**
```python
def multi_query_retrieve(query: str, k_per_query: int = 2) -> list:
 # Generate variations
 variation_prompt = PromptTemplate(
 template="""Generate 3 variations of this query:

Original: {query}

Variations:
1.""",
 input_variables=["query"]
 )

 chain = variation_prompt | llm | StrOutputParser()
 variations_text = chain.invoke({"query": query})

 # Parse variations (remove numbering)
 queries = [query] # Include original
 for line in variations_text.split('\n'):
 if '. ' in line:
 queries.append(line.split('. ', 1)[1])

 # Search with each
 all_docs = []
 for q in queries[:4]: # Limit to 4 total
 docs = vectorstore.similarity_search(q, k=k_per_query)
 all_docs.extend(docs)

 # Deduplicate
 seen = set()
 unique = []
 for doc in all_docs:
 doc_id = doc.page_content[:100]
 if doc_id not in seen:
 seen.add(doc_id)
 unique.append(doc)

 return unique
```

**Why this works:**
- Query: "What is Python used for?"
- Variations might be:
 - "Applications and use cases of Python programming"
 - "Python programming language common applications"
 - "Industries and domains using Python"
- Each variation retrieves different relevant docs

**Common mistakes:**
- Not including original query in list
- Not deduplicating (same doc retrieved multiple times)
- Parsing variations incorrectly (including line numbers)
- Retrieving too many per query (wasteful)

**Test:** Should retrieve 4-8 unique documents (more than single query)

---

### Task 3: Hybrid Search (6 minutes)

**Objective:** Combine semantic (vector) and keyword (BM25) search

**What you need to do:**
1. Create `BM25Retriever` from documents list
2. Create vector retriever from vectorstore
3. Use `EnsembleRetriever` to combine both
4. Set weights (e.g., [0.4, 0.6] = 40% keyword, 60% semantic)

**Code template:**
```python
from langchain.retrievers import BM25Retriever, EnsembleRetriever

def create_hybrid_retriever(documents: list, vectorstore, k: int = 3):
 # Keyword-based (BM25)
 bm25_retriever = BM25Retriever.from_documents(documents)
 bm25_retriever.k = k

 # Semantic (vector)
 vector_retriever = vectorstore.as_retriever(search_kwargs={"k": k})

 # Combine
 ensemble_retriever = EnsembleRetriever(
 retrievers=[bm25_retriever, vector_retriever],
 weights=[0.4, 0.6] # Experiment with different weights
 )

 return ensemble_retriever
```

**When each excels:**
- **BM25 (keyword)**: "async/await", "ES6+", exact phrases, technical terms
- **Vector (semantic)**: "asynchronous programming", synonyms, concepts
- **Hybrid**: Best of both worlds

**Common mistakes:**
- Not setting `k` on BM25 retriever
- Wrong weights sum (should add to 1.0)
- Not understanding when to use each (hybrid is usually best)

**Test:** Search "async functions" should find both exact matches and semantic variations

---

### Task 4: Re-ranking (8 minutes)

**Objective:** Score documents by true relevance, return top K

**What you need to do:**
1. Create prompt asking LLM to score relevance (1-10)
2. Loop through documents, score each
3. Parse score from LLM response (handle "8/10", "Score: 8", etc.)
4. Sort by score descending
5. Return top_k documents with scores

**Code template:**
```python
def rerank_documents(query: str, documents: list, top_k: int = 3) -> list:
 score_prompt = PromptTemplate(
 template="""Rate relevance of this document to the query (1-10):

Query: {query}

Document: {document}

Score (just the number):""",
 input_variables=["query", "document"]
 )

 chain = score_prompt | llm | StrOutputParser()

 # Score each
 scored_docs = []
 for doc in documents:
 try:
 score_text = chain.invoke({
 "query": query,
 "document": doc.page_content[:500] # Limit for efficiency
 })
 # Extract number
 score = float(''.join(filter(str.isdigit, score_text.split()[0])))
 scored_docs.append((doc, score))
 except:
 scored_docs.append((doc, 5)) # Default if parsing fails

 # Sort by score
 scored_docs.sort(key=lambda x: x[1], reverse=True)

 return scored_docs[:top_k]
```

**Why re-ranking works:**
- Initial retrieval: Fast but imprecise (vector similarity)
- Re-ranking: Slow but accurate (LLM understands nuance)
- Strategy: Retrieve 10-20, re-rank to top 3

**Common mistakes:**
- Not limiting document content (too expensive to score long docs)
- Not handling parsing errors (LLM might return "8 out of 10")
- Scoring too many documents (expensive)
- Not sorting before returning

**Test:** Lower-ranked initial results should sometimes move up after re-ranking

---

### Task 5: Complete Advanced RAG Pipeline (8 minutes)

**Objective:** Integrate all techniques into one pipeline

**What you need to do:**
1. Step 1: Transform query
2. Step 2: Retrieve many documents (using multi-query or hybrid)
3. Step 3: Re-rank to top K
4. Step 4: Generate answer with top documents
5. Return answer and sources

**Code template:**
```python
def advanced_rag(query: str, k_retrieve: int = 8, k_final: int = 3) -> dict:
 # Step 1: Transform
 transformed = transform_query(query)

 # Step 2: Retrieve (use multi-query or hybrid)
 docs = multi_query_retrieve(transformed, k_per_query=k_retrieve//3)
 # OR: docs = hybrid_retriever.get_relevant_documents(transformed)

 # Step 3: Re-rank
 reranked = rerank_documents(query, docs[:k_retrieve], top_k=k_final)

 # Step 4: Generate answer
 context = "\n\n".join([doc.page_content for doc, _ in reranked])

 answer_prompt = PromptTemplate(
 template="""Answer based on this context:

Context:
{context}

Question: {question}

Answer:""",
 input_variables=["context", "question"]
 )

 answer_chain = answer_prompt | llm | StrOutputParser()
 answer = answer_chain.invoke({"context": context, "question": query})

 return {
 "query": query,
 "transformed_query": transformed,
 "answer": answer,
 "sources": [doc for doc, _ in reranked]
 }
```

**Pipeline flow:**
```
"python decorators"
 ↓ Transform
"Python decorator functions and how they modify behavior"
 ↓ Multi-query / Hybrid (retrieve 8)
[8 potentially relevant docs]
 ↓ Re-rank (score all, keep top 3)
[3 most relevant docs]
 ↓ Generate answer
"Decorators in Python are functions that modify..."
```

**Common mistakes:**
- Using original query instead of transformed for retrieval
- Not limiting retrieved docs before re-ranking
- Forgetting to extract sources from tuples
- Not providing enough context to answer generation

**Test:** Should answer complex questions accurately with relevant sources

---

## Understanding the Complete Pipeline

### Example Walkthrough:

**Query:** "concurrent programming"

**Step 1 - Transform:**
- Original: "concurrent programming"
- Transformed: "concurrent and parallel programming languages, features, and patterns"

**Step 2 - Multi-Query Retrieve (k=8):**
- Query 1: "concurrent and parallel programming..."
- Query 2: "Programming languages with concurrency support"
- Query 3: "Concurrent execution patterns and techniques"
- Retrieved: 8 documents about Go, Rust, JavaScript async, Python threads

**Step 3 - Re-rank (top 3):**
- Score each of 8 docs for relevance
- Go goroutines: 9/10 (most relevant)
- Rust concurrency: 8/10
- JavaScript async: 7/10
- Python threads: 6/10
- ...

**Step 4 - Generate Answer:**
- Use top 3 docs as context
- LLM generates: "For concurrent programming, Go and Rust are excellent choices. Go features goroutines and channels..."

**Result:**
- Answer: High-quality, specific answer
- Sources: 3 most relevant documents

---

## Common Issues & Solutions

### Issue 1: Query transformation not helping

**Symptoms:**
- Transformed query similar to original
- No improvement in results

**Solutions:**
- Make prompt more specific about what to improve
- Add examples in prompt: "Bad: python, Good: Python programming language..."
- Specify to add context, domain terms, clarify intent

### Issue 2: Multi-query returns duplicates

**Symptoms:**
- Same document appears multiple times
- More results but not more coverage

**Solutions:**
- Ensure deduplication logic is correct
- Use longer doc_id (first 100+ chars)
- Check queries aren't too similar

### Issue 3: Hybrid search not better than vector alone

**Symptoms:**
- No improvement with ensemble
- Same results as vector search

**Solutions:**
- Adjust weights (try [0.5, 0.5] or [0.3, 0.7])
- Test with queries that have exact terms (like "ES6" or "React")
- Ensure BM25 is created correctly from documents

### Issue 4: Re-ranking too slow

**Symptoms:**
- Takes > 10 seconds
- High API costs

**Solutions:**
- Limit initial docs (retrieve 10 instead of 20)
- Limit document content (use [:300] instead of [:500])
- Cache scores for repeated queries
- Consider batch processing

### Issue 5: Final answer doesn't use sources

**Symptoms:**
- Generic answers
- Ignores retrieved context

**Solutions:**
- Improve answer generation prompt
- Explicitly instruct to "cite information from context"
- Check context is actually being passed
- Verify context isn't too long (LLM context limit)

---

## Performance Metrics

### Expected Improvements over Basic RAG:

| Technique | Accuracy Gain | Latency Cost | API Cost |
|-----------|--------------|--------------|----------|
| Query Transform | +15% | +0.5s | Low |
| Multi-Query | +10% | +1.5s | Medium |
| Hybrid Search | +20% | +0.2s | None |
| Re-ranking | +30% | +2s | High |
| **Complete Pipeline** | **+50%** | **+4s** | **High** |

### When to Use:

**Use advanced RAG when:**
- Accuracy is critical
- Users ask complex questions
- Domain is technical (exact terms matter)
- Cost/latency acceptable

**Stick with basic RAG when:**
- Speed is critical
- Questions are simple
- Budget is tight
- Good enough accuracy

---

## Validation Tests

Run the validation cell to check:

1. Query transformation expands queries
2. Multi-query retrieves unique documents
3. Hybrid retriever combines both methods
4. Re-ranking returns (doc, score) tuples
5. Complete pipeline returns answer + sources

All tests should pass. If any fail, review that section.

---

## Extension Challenges

### Challenge 1: Contextual Compression (Easy)
Extract only relevant sentences from documents:

```python
def compress_document(query: str, document: str) -> str:
 prompt = PromptTemplate(
 template="""Extract only sentences relevant to the query:

Query: {query}
Document: {document}

Relevant sentences:""",
 input_variables=["query", "document"]
 )
 # Extract and return
```

### Challenge 2: Parent-Child Retrieval (Medium)
Index small chunks, retrieve large parents:

```python
from langchain.retrievers import ParentDocumentRetriever
from langchain.storage import InMemoryStore

child_splitter = RecursiveCharacterTextSplitter(chunk_size=200)
parent_splitter = RecursiveCharacterTextSplitter(chunk_size=1000)

store = InMemoryStore()
retriever = ParentDocumentRetriever(
 vectorstore=vectorstore,
 docstore=store,
 child_splitter=child_splitter,
 parent_splitter=parent_splitter
)
```

### Challenge 3: Adaptive K (Medium)
Dynamically adjust how many documents to retrieve:

```python
def adaptive_k(query: str) -> int:
 # Analyze query complexity
 # Simple query → k=2
 # Complex query → k=5
 words = len(query.split())
 if words < 5:
 return 2
 elif words < 10:
 return 3
 else:
 return 5
```

### Challenge 4: Query Expansion (Hard)
Generate related terms and expand query:

```python
def expand_query(query: str) -> str:
 # Generate synonyms, related terms
 # Add to query for broader search
 expansion_prompt = """Generate 5 related terms for: {query}"""
 # Combine original + expansions
```

### Challenge 5: Result Diversity (Hard)
Ensure results cover different aspects:

```python
def diversify_results(docs: list, k: int) -> list:
 # Select docs that are different from each other
 # Use MMR (Maximal Marginal Relevance)
 # Or cluster and sample from each cluster
```

### Challenge 6: Evaluation Suite (Hard)
Measure system performance:

```python
def evaluate_rag_system(test_cases: list):
 # test_cases = [(query, expected_answer), ...]
 metrics = {
 "accuracy": 0,
 "latency": 0,
 "cost": 0
 }
 # Run tests, compute metrics
```

---

## Key Takeaways

1. **Query transformation** improves retrieval by making queries more specific
2. **Multi-query** increases recall by searching from multiple angles
3. **Hybrid search** combines strengths of semantic and keyword matching
4. **Re-ranking** improves precision through two-stage retrieval
5. **Complete pipeline** achieves 40-50% improvement over basic RAG

6. **Trade-offs matter**: Balance cost, latency, and accuracy
7. **Start simple**: Add complexity only when needed
8. **Measure impact**: Track metrics for each technique
9. **Production-ready**: These patterns used in real systems

---

## Next Steps

1. Complete Day 6 project
2. Experiment with different weights and parameters
3. Try extension challenges
4. Move to **Day 7: LangGraph Basics** for stateful AI applications

---

## Need Help?

**Stuck on Task 1?** Review lesson.ipynb Part 1
**Stuck on Task 2?** Parse variations carefully (split on '. ')
**Stuck on Task 3?** Check imports are correct
**Stuck on Task 4?** Handle score parsing errors with try/except
**Stuck on Task 5?** Follow the template step-by-step

**Still stuck?** Check `project_solution.ipynb` for complete implementations

---

## Debugging Tips

### Test each component individually:
```python
# Test transformation
print(transform_query("test"))

# Test multi-query
print(len(multi_query_retrieve("test")))

# Test hybrid
print(len(hybrid_retriever.get_relevant_documents("test")))

# Test re-ranking
docs = vectorstore.similarity_search("test", k=3)
print(rerank_documents("test", docs, top_k=2))
```

### Check intermediate results:
```python
# In advanced_rag, add print statements
print(f"Transformed: {transformed}")
print(f"Retrieved: {len(docs)}")
print(f"Reranked: {[(d.metadata, s) for d, s in reranked]}")
```

### Monitor API costs:
```python
import time

start = time.time()
result = advanced_rag("test")
print(f"Time: {time.time() - start:.2f}s")
```

---

Good luck building your advanced RAG system! This is production-quality AI engineering.

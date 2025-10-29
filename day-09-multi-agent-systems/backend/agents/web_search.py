"""
Web Search Agent for information gathering.
"""
import sys
import os
from typing import List, Dict, Any, Optional
from datetime import datetime
import re

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', '..', '..'))
from llm_config import load_llm
from langchain.schema import SystemMessage, HumanMessage

# Try to import search tools
try:
 from langchain_community.tools import DuckDuckGoSearchRun
 SEARCH_AVAILABLE = True
except ImportError:
 SEARCH_AVAILABLE = False
 print("Warning: DuckDuckGoSearchRun not available. Install with: pip install duckduckgo-search")

llm = load_llm()


class WebSearchAgent:
 """Conducts web searches for research."""

 def __init__(self):
 self.name = "web_search"
 self.max_results = 10
 self.search_tool = DuckDuckGoSearchRun() if SEARCH_AVAILABLE else None

 def search(
 self,
 query: str,
 num_results: int = 5,
 source_types: Optional[List[str]] = None
 ) -> List[Dict[str, Any]]:
 """
 Search web and return structured results.

 Args:
 query: Search query
 num_results: Number of results to return
 source_types: Preferred source types (academic, news, etc.)

 Returns:
 List of source dictionaries
 """
 if not self.search_tool:
 # Return mock results if search not available
 return self._mock_search_results(query, num_results)

 # Enhance query for better results
 enhanced_query = self._enhance_query(query, source_types)

 print(f" Searching: {enhanced_query}")

 try:
 # Execute search
 results_text = self.search_tool.run(enhanced_query)

 # Parse and structure results
 sources = self._parse_results(results_text, query)

 # Score credibility
 for source in sources:
 source["credibility_score"] = self._score_credibility(source)

 # Sort by credibility
 sources.sort(key=lambda x: x["credibility_score"], reverse=True)

 return sources[:num_results]

 except Exception as e:
 print(f" Search error: {e}")
 return self._mock_search_results(query, num_results)

 def _enhance_query(self, query: str, source_types: Optional[List[str]] = None) -> str:
 """
 Enhance query for better search results.

 Args:
 query: Original query
 source_types: Preferred source types

 Returns:
 Enhanced query string
 """
 # Add temporal constraints for recent info
 current_year = datetime.now().year
 enhanced = f"{query} {current_year} {current_year-1}"

 # Add source type constraints
 if source_types:
 if "academic" in source_types:
 enhanced += " site:.edu OR site:.gov OR site:arxiv.org"
 elif "news" in source_types:
 enhanced += " site:reuters.com OR site:bbc.com OR site:nytimes.com"

 return enhanced

 def _parse_results(self, results_text: str, query: str) -> List[Dict[str, Any]]:
 """
 Parse search results into structured format.

 Args:
 results_text: Raw search results
 query: Original query

 Returns:
 List of structured sources
 """
 # DuckDuckGo returns results as text
 # Try to parse into structured format
 sources = []

 # Split by common delimiters
 chunks = re.split(r'\n\n+', results_text)

 for i, chunk in enumerate(chunks[:10]): # Limit to 10 results
 if len(chunk.strip()) < 20:
 continue

 # Try to extract URL if present
 url_match = re.search(r'https?://[^\s]+', chunk)
 url = url_match.group(0) if url_match else f"https://example.com/result_{i+1}"

 # Use chunk as snippet
 snippet = chunk[:300].strip()

 # Generate title from first line or snippet
 title_match = re.match(r'^([^\n]+)', chunk)
 title = title_match.group(1) if title_match else snippet[:100]

 sources.append({
 "url": url,
 "title": title,
 "snippet": snippet,
 "source_type": self._classify_source_type(url),
 "credibility_score": 0.5, # Will be scored later
 "date": None,
 "accessed_at": datetime.now().isoformat(),
 "query": query
 })

 # If no sources parsed, create at least one entry
 if not sources:
 sources.append({
 "url": "https://example.com/search_result",
 "title": f"Search results for: {query}",
 "snippet": results_text[:300],
 "source_type": "web",
 "credibility_score": 0.5,
 "date": None,
 "accessed_at": datetime.now().isoformat(),
 "query": query
 })

 return sources

 def _classify_source_type(self, url: str) -> str:
 """
 Classify source type based on URL.

 Args:
 url: Source URL

 Returns:
 Source type string
 """
 url_lower = url.lower()

 if any(domain in url_lower for domain in ['.edu', '.gov', 'arxiv.org', 'scholar.google']):
 return "academic"
 elif any(domain in url_lower for domain in ['reuters.com', 'bbc.com', 'nytimes.com', 'wsj.com']):
 return "news"
 elif any(domain in url_lower for domain in ['medium.com', 'blog', 'wordpress']):
 return "blog"
 elif any(domain in url_lower for domain in ['github.com', 'stackoverflow']):
 return "technical"
 else:
 return "web"

 def _score_credibility(self, source: Dict[str, Any]) -> float:
 """
 Score source credibility.

 Args:
 source: Source dictionary

 Returns:
 Credibility score (0-1)
 """
 score = 0.5 # Base score

 url = source.get("url", "").lower()

 # Boost for authoritative domains
 authoritative_domains = [
 ".edu", ".gov", ".org", ".ac.",
 "nature.com", "science.org", "ieee.org",
 "reuters.com", "bbc.com", "nytimes.com",
 "wsj.com", "economist.com", "arxiv.org",
 "github.com", "stackoverflow.com"
 ]

 if any(domain in url for domain in authoritative_domains):
 score += 0.3

 # Boost for HTTPS
 if url.startswith("https"):
 score += 0.1

 # Boost for recent dates (if available)
 if source.get("date"):
 try:
 # Parse date and check if recent
 # Simplified: just boost if date exists
 score += 0.1
 except:
 pass

 # Cap at 1.0
 return min(score, 1.0)

 def _mock_search_results(self, query: str, num_results: int) -> List[Dict[str, Any]]:
 """
 Generate mock search results when real search unavailable.

 Args:
 query: Search query
 num_results: Number of results

 Returns:
 List of mock sources
 """
 sources = []
 for i in range(num_results):
 sources.append({
 "url": f"https://example.com/article_{i+1}",
 "title": f"Research article about {query} - Result {i+1}",
 "snippet": f"This is a mock search result for '{query}'. In production, this would contain actual search results from the web.",
 "source_type": "web",
 "credibility_score": 0.6,
 "date": datetime.now().strftime("%Y-%m-%d"),
 "accessed_at": datetime.now().isoformat(),
 "query": query
 })
 return sources

 def extract_key_info(self, sources: List[Dict[str, Any]], sub_question: str) -> str:
 """
 Extract key information from sources using LLM.

 Args:
 sources: List of sources
 sub_question: Sub-question being researched

 Returns:
 Extracted key information
 """
 # Format sources for LLM
 sources_text = self._format_sources(sources)

 prompt = f"""Sub-question: {sub_question}

Sources found:
{sources_text}

Based on these sources, extract the key information that answers the sub-question.

Provide:
1. Main findings (2-3 paragraphs)
2. Key facts and data points
3. Important quotes or statistics
4. Source references for claims

Be concise but comprehensive.
"""

 response = llm.invoke([
 SystemMessage(content="You are a Research Analyst. Extract key information from sources."),
 HumanMessage(content=prompt)
 ])

 return response.content

 def _format_sources(self, sources: List[Dict[str, Any]]) -> str:
 """Format sources for display."""
 formatted = []
 for i, source in enumerate(sources, 1):
 formatted.append(f"""
Source {i}: {source['title']}
URL: {source['url']}
Type: {source['source_type']}
Credibility: {source['credibility_score']:.2f}
Snippet: {source['snippet'][:200]}...
""")
 return "\n".join(formatted)


# Node function for LangGraph
def research_node(state: Dict[str, Any]) -> Dict[str, Any]:
 """
 Research node for LangGraph workflow.

 Args:
 state: Current research state

 Returns:
 Updated state with findings and sources
 """
 searcher = WebSearchAgent()

 sub_questions = state.get("sub_questions", [])
 iteration = state.get("iteration_count", 0)

 print(f"\n RESEARCHER: Conducting research (Iteration {iteration + 1})...")

 all_findings = []
 all_sources = []
 research_steps = []

 for sq in sub_questions:
 if sq["status"] == "completed":
 continue

 print(f"\n Researching: {sq['question']}")

 start_time = __import__('time').time()

 # Search for information
 sources = searcher.search(sq["question"], num_results=5)

 # Extract key information
 key_info = searcher.extract_key_info(sources, sq["question"])

 duration = __import__('time').time() - start_time

 # Create finding
 finding = {
 "sub_question_id": sq["id"],
 "finding": key_info,
 "sources": sources,
 "confidence": 0.7, # Will be updated by validator
 "validated": False
 }

 all_findings.append(finding)
 all_sources.extend(sources)

 # Track research step
 research_steps.append({
 "agent_name": "web_search",
 "action": f"research_subquestion_{sq['id']}",
 "input_data": sq["question"],
 "output_data": f"Found {len(sources)} sources",
 "timestamp": __import__('time').time(),
 "duration": duration,
 "metadata": {"sub_question_id": sq["id"]}
 })

 print(f" Found {len(sources)} sources")

 # Mark sub-question as completed
 sq["status"] = "researched"

 print(f"\n Research complete: {len(all_findings)} findings from {len(all_sources)} sources")

 return {
 "findings": all_findings,
 "sources": all_sources,
 "current_status": "research_complete",
 "research_steps": research_steps
 }

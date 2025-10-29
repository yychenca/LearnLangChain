"""
Research tools for Deep Research Agent System.
"""
from typing import List, Dict, Any, Optional

# Try to import search tools
try:
    from langchain_community.tools import DuckDuckGoSearchRun
    DUCKDUCKGO_AVAILABLE = True
except ImportError:
    DUCKDUCKGO_AVAILABLE = False
    print("DuckDuckGo search not available. Install with: pip install duckduckgo-search")

try:
    from langchain_community.tools import WikipediaQueryRun
    from langchain_community.utilities import WikipediaAPIWrapper
    WIKIPEDIA_AVAILABLE = True
except ImportError:
    WIKIPEDIA_AVAILABLE = False
    print("Wikipedia search not available. Install with: pip install wikipedia")


class ResearchTools:
    """Unified interface for research tools."""

    def __init__(self):
        """Initialize research tools."""
        # Web search
        self.web_search = DuckDuckGoSearchRun() if DUCKDUCKGO_AVAILABLE else None

        # Wikipedia
        if WIKIPEDIA_AVAILABLE:
            wikipedia_wrapper = WikipediaAPIWrapper()
            self.wikipedia = WikipediaQueryRun(api_wrapper=wikipedia_wrapper)
        else:
            self.wikipedia = None

    def search_web(self, query: str, max_results: int = 5) -> str:
        """
        Search the web using DuckDuckGo.

        Args:
            query: Search query
            max_results: Maximum number of results

        Returns:
            Search results as string
        """
        if not self.web_search:
            return f"Web search unavailable. Mock results for: {query}"

        try:
            results = self.web_search.run(query)
            return results
        except Exception as e:
            return f"Search error: {e}"

    def search_wikipedia(self, query: str) -> str:
        """
        Search Wikipedia.

        Args:
            query: Search query

        Returns:
            Wikipedia content
        """
        if not self.wikipedia:
            return f"Wikipedia unavailable. Mock results for: {query}"

        try:
            results = self.wikipedia.run(query)
            return results
        except Exception as e:
            return f"Wikipedia error: {e}"

    def unified_search(
        self,
        query: str,
        source_types: Optional[List[str]] = None
    ) -> Dict[str, Any]:
        """
        Search multiple sources and combine results.

        Args:
            query: Search query
            source_types: List of source types ("web", "wikipedia", "all")

        Returns:
            Combined search results
        """
        if source_types is None:
            source_types = ["all"]

        results = {
            "query": query,
            "sources": []
        }

        # Web search
        if "web" in source_types or "all" in source_types:
            if self.web_search:
                try:
                    web_results = self.web_search.run(query)
                    results["sources"].append({
                        "type": "web",
                        "content": web_results
                    })
                except Exception as e:
                    results["sources"].append({
                        "type": "web",
                        "content": f"Error: {e}"
                    })

        # Wikipedia search
        if "wikipedia" in source_types or "all" in source_types:
            if self.wikipedia:
                try:
                    wiki_results = self.wikipedia.run(query)
                    results["sources"].append({
                        "type": "wikipedia",
                        "content": wiki_results
                    })
                except Exception as e:
                    results["sources"].append({
                        "type": "wikipedia",
                        "content": f"Error: {e}"
                    })

        return results


# Global tool instances
research_tools = ResearchTools()


# Individual tool functions for LangChain
def web_search_tool(query: str) -> str:
    """
    Web search tool function.

    Args:
        query: Search query

    Returns:
        Search results
    """
    return research_tools.search_web(query)


def wikipedia_tool(query: str) -> str:
    """
    Wikipedia search tool function.

    Args:
        query: Search query

    Returns:
        Wikipedia content
    """
    return research_tools.search_wikipedia(query)


def research_tool(query: str, source_type: str = "all") -> str:
    """
    Unified research tool.

    Args:
        query: Search query
        source_type: Type of source ("web", "wikipedia", "all")

    Returns:
        Combined search results as string
    """
    results = research_tools.unified_search(query, [source_type])

    # Format results as string
    output_parts = [f"Search Query: {query}", ""]

    for source in results["sources"]:
        output_parts.append(f"=== {source['type'].upper()} ===")
        output_parts.append(source["content"])
        output_parts.append("")

    return "\n".join(output_parts)


# Tool metadata for agent creation
TOOL_METADATA = [
    {
        "name": "web_search",
        "description": "Search the web for current information. Use this for recent events, news, or general web content.",
        "function": web_search_tool,
        "available": DUCKDUCKGO_AVAILABLE
    },
    {
        "name": "wikipedia",
        "description": "Search Wikipedia for factual, encyclopedic information. Use this for definitions, history, and general knowledge.",
        "function": wikipedia_tool,
        "available": WIKIPEDIA_AVAILABLE
    },
    {
        "name": "research",
        "description": "Comprehensive search across multiple sources (web and Wikipedia). Use for thorough research.",
        "function": research_tool,
        "available": DUCKDUCKGO_AVAILABLE or WIKIPEDIA_AVAILABLE
    }
]


def get_available_tools() -> List[Dict[str, Any]]:
    """
    Get list of available research tools.

    Returns:
        List of tool metadata dictionaries
    """
    return [tool for tool in TOOL_METADATA if tool["available"]]


def get_tool_by_name(name: str):
    """
    Get tool function by name.

    Args:
        name: Tool name

    Returns:
        Tool function or None
    """
    for tool in TOOL_METADATA:
        if tool["name"] == name and tool["available"]:
            return tool["function"]

    return None

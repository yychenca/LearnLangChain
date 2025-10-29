"""
Citation Manager for source tracking and formatting.
"""
from typing import List, Dict, Any
from datetime import datetime
import re


class CitationManager:
    """Manages citations and source formatting."""

    def __init__(self, style: str = "APA"):
        """
        Initialize citation manager.

        Args:
            style: Citation style (APA, MLA, Chicago)
        """
        self.name = "citation_manager"
        self.style = style
        self.citations = []

    def add_sources(self, sources: List[Dict[str, Any]]) -> None:
        """
        Add sources to citation list.

        Args:
            sources: List of source dictionaries
        """
        for source in sources:
            if source not in self.citations:
                self.citations.append(source)

    def format_citations(self, sources: List[Dict[str, Any]] = None) -> List[str]:
        """
        Format citations in specified style.

        Args:
            sources: Sources to format (uses self.citations if None)

        Returns:
            List of formatted citation strings
        """
        sources_to_format = sources if sources is not None else self.citations

        if self.style.upper() == "APA":
            return self._format_apa(sources_to_format)
        elif self.style.upper() == "MLA":
            return self._format_mla(sources_to_format)
        elif self.style.upper() == "CHICAGO":
            return self._format_chicago(sources_to_format)
        else:
            return self._format_simple(sources_to_format)

    def _format_apa(self, sources: List[Dict[str, Any]]) -> List[str]:
        """
        Format citations in APA style.

        APA Format:
        Author. (Year). Title. Source. URL

        Args:
            sources: Sources to format

        Returns:
            List of APA formatted citations
        """
        formatted = []

        for source in sources:
            parts = []

            # Author (if available)
            author = source.get("author", "Unknown Author")
            parts.append(f"{author}.")

            # Year
            year = self._extract_year(source)
            parts.append(f"({year}).")

            # Title
            title = source.get("title", "Untitled")
            parts.append(f"{title}.")

            # Source type
            source_type = source.get("source_type", "Web").title()
            parts.append(f"{source_type}.")

            # URL
            url = source.get("url", "")
            if url:
                parts.append(f"Retrieved from {url}")

            formatted.append(" ".join(parts))

        return formatted

    def _format_mla(self, sources: List[Dict[str, Any]]) -> List[str]:
        """
        Format citations in MLA style.

        MLA Format:
        Author. "Title." Source, Date, URL.

        Args:
            sources: Sources to format

        Returns:
            List of MLA formatted citations
        """
        formatted = []

        for source in sources:
            parts = []

            # Author
            author = source.get("author", "Unknown Author")
            parts.append(f"{author}.")

            # Title
            title = source.get("title", "Untitled")
            parts.append(f'"{title}."')

            # Source
            source_type = source.get("source_type", "Web").title()
            parts.append(f"{source_type},")

            # Date
            date = source.get("date") or source.get("accessed_at", "n.d.")
            parts.append(f"{date},")

            # URL
            url = source.get("url", "")
            if url:
                parts.append(f"{url}.")

            formatted.append(" ".join(parts))

        return formatted

    def _format_chicago(self, sources: List[Dict[str, Any]]) -> List[str]:
        """
        Format citations in Chicago style.

        Chicago Format:
        Author. "Title." Source (Date): URL.

        Args:
            sources: Sources to format

        Returns:
            List of Chicago formatted citations
        """
        formatted = []

        for source in sources:
            parts = []

            # Author
            author = source.get("author", "Unknown Author")
            parts.append(f"{author}.")

            # Title
            title = source.get("title", "Untitled")
            parts.append(f'"{title}."')

            # Source
            source_type = source.get("source_type", "Web").title()

            # Date
            date = source.get("date") or self._extract_year(source)

            parts.append(f"{source_type} ({date}):")

            # URL
            url = source.get("url", "")
            if url:
                parts.append(f"{url}.")

            formatted.append(" ".join(parts))

        return formatted

    def _format_simple(self, sources: List[Dict[str, Any]]) -> List[str]:
        """
        Format citations in simple style.

        Args:
            sources: Sources to format

        Returns:
            List of simple formatted citations
        """
        formatted = []

        for source in sources:
            title = source.get("title", "Untitled")
            url = source.get("url", "No URL")
            date = source.get("date") or source.get("accessed_at", "Unknown date")

            formatted.append(f"{title} - {url} (Accessed: {date})")

        return formatted

    def _extract_year(self, source: Dict[str, Any]) -> str:
        """
        Extract year from source.

        Args:
            source: Source dictionary

        Returns:
            Year string
        """
        # Try to get from date field
        date = source.get("date")
        if date:
            # Extract year (YYYY)
            year_match = re.search(r'\d{4}', str(date))
            if year_match:
                return year_match.group(0)

        # Try to get from accessed_at
        accessed = source.get("accessed_at")
        if accessed:
            try:
                dt = datetime.fromisoformat(accessed.replace('Z', '+00:00'))
                return str(dt.year)
            except:
                pass

        # Default to current year
        return str(datetime.now().year)

    def generate_bibliography(
        self,
        sources: List[Dict[str, Any]] = None,
        group_by_type: bool = False
    ) -> str:
        """
        Generate formatted bibliography.

        Args:
            sources: Sources to include (uses self.citations if None)
            group_by_type: Group citations by source type

        Returns:
            Formatted bibliography string
        """
        sources_to_use = sources if sources is not None else self.citations

        # Remove duplicates based on URL
        unique_sources = []
        seen_urls = set()
        for source in sources_to_use:
            url = source.get("url", "")
            if url not in seen_urls:
                unique_sources.append(source)
                seen_urls.add(url)

        # Sort alphabetically by title
        unique_sources.sort(key=lambda x: x.get("title", "").lower())

        if group_by_type:
            return self._generate_grouped_bibliography(unique_sources)
        else:
            return self._generate_standard_bibliography(unique_sources)

    def _generate_standard_bibliography(self, sources: List[Dict[str, Any]]) -> str:
        """Generate standard bibliography."""
        citations = self.format_citations(sources)

        parts = [
            "## References",
            ""
        ]

        for i, citation in enumerate(citations, 1):
            parts.append(f"{i}. {citation}")

        return "\n".join(parts)

    def _generate_grouped_bibliography(self, sources: List[Dict[str, Any]]) -> str:
        """Generate bibliography grouped by source type."""
        # Group sources by type
        grouped = {}
        for source in sources:
            source_type = source.get("source_type", "Other")
            if source_type not in grouped:
                grouped[source_type] = []
            grouped[source_type].append(source)

        parts = [
            "## References",
            ""
        ]

        # Generate sections for each type
        for source_type in sorted(grouped.keys()):
            type_sources = grouped[source_type]
            citations = self.format_citations(type_sources)

            parts.append(f"### {source_type.title()} Sources")
            parts.append("")

            for i, citation in enumerate(citations, 1):
                parts.append(f"{i}. {citation}")

            parts.append("")

        return "\n".join(parts)

    def get_citation_by_url(self, url: str) -> str:
        """
        Get formatted citation for a specific URL.

        Args:
            url: Source URL

        Returns:
            Formatted citation string
        """
        for source in self.citations:
            if source.get("url") == url:
                formatted = self.format_citations([source])
                return formatted[0] if formatted else ""

        return ""

    def get_citation_count(self) -> int:
        """Get total number of unique citations."""
        unique_urls = set(s.get("url", "") for s in self.citations)
        return len(unique_urls)

    def get_sources_by_type(self, source_type: str) -> List[Dict[str, Any]]:
        """
        Get all sources of a specific type.

        Args:
            source_type: Type of source (academic, news, etc.)

        Returns:
            List of matching sources
        """
        return [
            s for s in self.citations
            if s.get("source_type", "").lower() == source_type.lower()
        ]

    def get_credibility_stats(self) -> Dict[str, Any]:
        """
        Get credibility statistics for sources.

        Returns:
            Dictionary with credibility stats
        """
        if not self.citations:
            return {
                "average": 0.0,
                "min": 0.0,
                "max": 0.0,
                "high_credibility_count": 0,
                "low_credibility_count": 0
            }

        scores = [s.get("credibility_score", 0.5) for s in self.citations]

        return {
            "average": sum(scores) / len(scores),
            "min": min(scores),
            "max": max(scores),
            "high_credibility_count": len([s for s in scores if s >= 0.7]),
            "low_credibility_count": len([s for s in scores if s < 0.5])
        }

    def export_bibtex(self, sources: List[Dict[str, Any]] = None) -> str:
        """
        Export citations in BibTeX format.

        Args:
            sources: Sources to export (uses self.citations if None)

        Returns:
            BibTeX formatted string
        """
        sources_to_export = sources if sources is not None else self.citations

        entries = []

        for i, source in enumerate(sources_to_export, 1):
            # Generate cite key
            title = source.get("title", "Untitled").replace(" ", "")[:20]
            year = self._extract_year(source)
            cite_key = f"{title}{year}"

            # Create BibTeX entry
            entry_parts = [
                f"@misc{{{cite_key},",
                f"  title = {{{source.get('title', 'Untitled')}}},",
                f"  author = {{{source.get('author', 'Unknown')}}},",
                f"  year = {{{year}}},",
                f"  url = {{{source.get('url', '')}}},",
                f"  note = {{Accessed: {source.get('accessed_at', 'Unknown')}}}"
                "}"
            ]

            entries.append("\n".join(entry_parts))

        return "\n\n".join(entries)

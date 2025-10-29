"""
Validator Agent for fact-checking and validation.
"""
import sys
import os
from typing import List, Dict, Any
import re

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', '..', '..'))
from llm_config import load_llm
from langchain.schema import SystemMessage, HumanMessage

llm = load_llm()


class ValidatorAgent:
 """Validates research findings."""

 def __init__(self):
 self.name = "validator"
 self.system_prompt = """You are a Fact Validation Expert.

Your job is to:
1. Cross-reference claims across multiple sources
2. Identify conflicting information
3. Assess confidence in findings
4. Flag unverified or questionable claims

For each claim:
- VERIFIED: Supported by multiple reliable sources
- PARTIALLY_VERIFIED: Some support, but limited sources
- CONFLICTING: Sources provide contradictory information
- UNVERIFIED: No solid evidence found

Provide confidence scores (0-1) based on:
- Number of supporting sources
- Source credibility
- Consistency across sources
- Recency of information
"""

 def validate(
 self,
 findings: List[Dict[str, Any]],
 all_sources: List[Dict[str, Any]]
 ) -> Dict[str, Any]:
 """
 Validate findings against sources.

 Args:
 findings: Research findings to validate
 all_sources: All available sources

 Returns:
 Validation results
 """
 print(f"\n Validating {len(findings)} findings...")

 validated_facts = []
 conflicts = []
 overall_confidence = 0.0

 for finding in findings:
 # Extract claims from finding
 claims = self._extract_claims(finding)

 finding_sources = finding.get("sources", [])

 for claim in claims:
 # Validate claim
 validation = self._validate_claim(claim, finding_sources, all_sources)

 if validation["verified"]:
 validated_facts.append({
 "claim": claim,
 "confidence": validation["confidence"],
 "supporting_sources": validation["supporting_sources"],
 "sub_question_id": finding.get("sub_question_id")
 })
 overall_confidence += validation["confidence"]

 if validation.get("conflicting"):
 conflicts.append({
 "claim": claim,
 "conflict": validation["conflict_details"],
 "sub_question_id": finding.get("sub_question_id")
 })

 # Calculate overall confidence
 if validated_facts:
 overall_confidence /= len(validated_facts)
 else:
 overall_confidence = 0.5

 print(f" Validated {len(validated_facts)} facts")
 if conflicts:
 print(f" Found {len(conflicts)} conflicts")
 print(f" Overall confidence: {overall_confidence:.2f}")

 return {
 "validated_facts": validated_facts,
 "conflicts": conflicts,
 "overall_confidence": overall_confidence,
 "validation_summary": self._generate_summary(validated_facts, conflicts)
 }

 def _extract_claims(self, finding: Dict[str, Any]) -> List[str]:
 """
 Extract individual claims from finding.

 Args:
 finding: Finding dictionary

 Returns:
 List of claim strings
 """
 finding_text = finding.get("finding", "")

 # Split by sentences
 sentences = re.split(r'[.!?]+', finding_text)

 # Filter for substantive claims (longer sentences with facts)
 claims = []
 for sentence in sentences:
 sentence = sentence.strip()
 # Look for sentences with numbers, dates, or specific entities
 if len(sentence) > 30 and (
 re.search(r'\d+', sentence) or
 re.search(r'\b(is|are|was|were|has|have|shows|demonstrates)\b', sentence)
 ):
 claims.append(sentence)

 # Limit to top 5 claims per finding
 return claims[:5]

 def _validate_claim(
 self,
 claim: str,
 primary_sources: List[Dict[str, Any]],
 all_sources: List[Dict[str, Any]]
 ) -> Dict[str, Any]:
 """
 Validate a single claim.

 Args:
 claim: Claim to validate
 primary_sources: Sources directly related to this claim
 all_sources: All available sources for cross-reference

 Returns:
 Validation result dictionary
 """
 # Use LLM to validate claim
 prompt = f"""Claim: {claim}

Primary Sources:
{self._format_sources(primary_sources[:3])}

Additional Sources (for cross-reference):
{self._format_sources(all_sources[:3])}

Validate this claim:
1. Is it supported by the sources?
2. Are there any conflicts or contradictions?
3. What's the confidence level (0-1)?

Respond in this format:
STATUS: VERIFIED/PARTIALLY_VERIFIED/CONFLICTING/UNVERIFIED
CONFIDENCE: 0.XX
SUPPORTING_SOURCES: [list URLs]
CONFLICTS: [describe any conflicts, or "None"]
"""

 try:
 response = llm.invoke([
 SystemMessage(content=self.system_prompt),
 HumanMessage(content=prompt)
 ])

 # Parse validation result
 result = self._parse_validation(response.content)

 # Enhance with source credibility scores
 if primary_sources:
 avg_credibility = sum(s.get("credibility_score", 0.5) for s in primary_sources) / len(primary_sources)
 result["confidence"] = (result["confidence"] + avg_credibility) / 2

 return result

 except Exception as e:
 print(f" Validation error: {e}")
 # Return conservative default
 return {
 "verified": False,
 "confidence": 0.5,
 "supporting_sources": [],
 "conflicting": False,
 "conflict_details": None
 }

 def _parse_validation(self, content: str) -> Dict[str, Any]:
 """
 Parse validation result from LLM response.

 Args:
 content: LLM response

 Returns:
 Parsed validation dictionary
 """
 result = {
 "verified": False,
 "confidence": 0.5,
 "supporting_sources": [],
 "conflicting": False,
 "conflict_details": None
 }

 # Parse STATUS
 status_match = re.search(r'STATUS:\s*(VERIFIED|PARTIALLY_VERIFIED|CONFLICTING|UNVERIFIED)', content, re.IGNORECASE)
 if status_match:
 status = status_match.group(1).upper()
 result["verified"] = status in ["VERIFIED", "PARTIALLY_VERIFIED"]
 result["conflicting"] = status == "CONFLICTING"

 # Parse CONFIDENCE
 conf_match = re.search(r'CONFIDENCE:\s*(\d*\.?\d+)', content)
 if conf_match:
 try:
 result["confidence"] = float(conf_match.group(1))
 except:
 pass

 # Parse SUPPORTING_SOURCES
 sources_match = re.search(r'SUPPORTING_SOURCES:\s*\[([^\]]+)\]', content)
 if sources_match:
 sources_text = sources_match.group(1)
 # Extract URLs
 urls = re.findall(r'https?://[^\s,\]]+', sources_text)
 result["supporting_sources"] = urls

 # Parse CONFLICTS
 conflicts_match = re.search(r'CONFLICTS:\s*(.+?)(?:\n|$)', content)
 if conflicts_match:
 conflicts_text = conflicts_match.group(1).strip()
 if conflicts_text.lower() not in ["none", "no conflicts", "n/a"]:
 result["conflict_details"] = conflicts_text

 return result

 def identify_knowledge_gaps(
 self,
 findings: List[Dict[str, Any]],
 sub_questions: List[Dict[str, Any]],
 validated_facts: List[Dict[str, Any]]
 ) -> List[str]:
 """
 Identify knowledge gaps in research.

 Args:
 findings: Current findings
 sub_questions: Original sub-questions
 validated_facts: Validated facts

 Returns:
 List of knowledge gaps
 """
 prompt = f"""Research Sub-questions:
{self._format_subquestions(sub_questions)}

Findings Found:
{len(findings)} findings

Validated Facts:
{len(validated_facts)} validated facts

Analyze the research and identify:
1. Sub-questions that are incompletely answered
2. Missing critical information
3. Areas needing more evidence
4. Contradictions that need resolution

List 2-5 specific knowledge gaps that should be addressed.

Format:
1. [Gap description]
2. [Gap description]
...
"""

 try:
 response = llm.invoke([
 SystemMessage(content=self.system_prompt),
 HumanMessage(content=prompt)
 ])

 gaps = self._parse_list_items(response.content)
 return gaps[:5] # Limit to 5 gaps

 except Exception as e:
 print(f" Gap analysis error: {e}")
 return []

 def _format_sources(self, sources: List[Dict[str, Any]]) -> str:
 """Format sources for display."""
 if not sources:
 return "No sources available."

 formatted = []
 for i, source in enumerate(sources, 1):
 formatted.append(f"{i}. {source.get('title', 'Untitled')} - {source.get('url', 'No URL')} (Credibility: {source.get('credibility_score', 0.5):.2f})")

 return "\n".join(formatted)

 def _format_subquestions(self, sub_questions: List[Dict[str, Any]]) -> str:
 """Format sub-questions for display."""
 return "\n".join([
 f"{sq['priority']}. {sq['question']}"
 for sq in sub_questions
 ])

 def _parse_list_items(self, content: str) -> List[str]:
 """Parse numbered list items from text."""
 items = []
 lines = content.strip().split('\n')

 for line in lines:
 line = line.strip()
 # Match "1. Item" or "- Item" or "* Item"
 match = re.match(r'^[\d\-\*]+\.?\s+(.+)$', line)
 if match:
 items.append(match.group(1).strip())

 return items

 def _generate_summary(
 self,
 validated_facts: List[Dict[str, Any]],
 conflicts: List[Dict[str, Any]]
 ) -> str:
 """Generate validation summary."""
 summary = f"Validated {len(validated_facts)} facts"

 if conflicts:
 summary += f" with {len(conflicts)} conflicts identified"

 return summary


# Node function for LangGraph
def validator_node(state: Dict[str, Any]) -> Dict[str, Any]:
 """
 Validator node for LangGraph workflow.

 Args:
 state: Current research state

 Returns:
 Updated state with validation results
 """
 validator = ValidatorAgent()

 findings = state.get("findings", [])
 sources = state.get("sources", [])

 print(f"\n VALIDATOR: Validating findings...")

 start_time = __import__('time').time()

 # Validate findings
 validation_result = validator.validate(findings, sources)

 duration = __import__('time').time() - start_time

 # Update findings with validation status
 for finding in findings:
 finding["validated"] = True
 # Update confidence based on validation
 sq_id = finding.get("sub_question_id")
 matching_facts = [
 f for f in validation_result["validated_facts"]
 if f.get("sub_question_id") == sq_id
 ]
 if matching_facts:
 avg_conf = sum(f["confidence"] for f in matching_facts) / len(matching_facts)
 finding["confidence"] = avg_conf

 return {
 "validated_facts": validation_result["validated_facts"],
 "conflicting_info": validation_result["conflicts"],
 "confidence_scores": {
 "overall": validation_result["overall_confidence"]
 },
 "current_status": "validation_complete",
 "research_steps": [{
 "agent_name": "validator",
 "action": "validate_findings",
 "input_data": f"{len(findings)} findings",
 "output_data": f"{len(validation_result['validated_facts'])} validated",
 "timestamp": __import__('time').time(),
 "duration": duration,
 "metadata": {
 "conflicts": len(validation_result["conflicts"]),
 "overall_confidence": validation_result["overall_confidence"]
 }
 }]
 }

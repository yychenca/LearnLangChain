"""
Synthesizer Agent for comprehensive report generation.
"""
import sys
import os
from typing import List, Dict, Any
import re

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', '..', '..'))
from llm_config import load_llm
from langchain.schema import SystemMessage, HumanMessage

llm = load_llm()


class SynthesizerAgent:
 """Synthesizes research into comprehensive reports."""

 def __init__(self):
 self.name = "synthesizer"
 self.system_prompt = """You are a Research Report Writer.

Create comprehensive, well-structured research reports with:
- Executive Summary (150-200 words): High-level overview of findings
- Detailed Findings: Organized by sub-question, with evidence
- Key Insights: Main takeaways and patterns identified
- Confidence Assessment: Overall reliability of information
- Knowledge Gaps: What remains unknown or uncertain
- Recommendations: Next steps or areas for further research

Use professional academic writing style:
- Clear, concise language
- Evidence-based claims
- Proper structure and organization
- Objective tone
"""

 def synthesize(
 self,
 question: str,
 sub_questions: List[Dict[str, Any]],
 findings: List[Dict[str, Any]],
 validated_facts: List[Dict[str, Any]],
 sources: List[Dict[str, Any]],
 conflicts: List[Dict[str, Any]] = None
 ) -> Dict[str, Any]:
 """
 Generate comprehensive research report.

 Args:
 question: Original research question
 sub_questions: Research sub-questions
 findings: Research findings
 validated_facts: Validated facts
 sources: All sources
 conflicts: Conflicting information

 Returns:
 Report dictionary
 """
 print(f"\n SYNTHESIZER: Generating comprehensive report...")

 # Generate executive summary
 exec_summary = self._generate_executive_summary(
 question, findings, validated_facts
 )

 # Generate detailed findings
 detailed_findings = self._generate_detailed_findings(
 sub_questions, findings, validated_facts
 )

 # Generate key insights
 insights = self._generate_insights(findings, validated_facts)

 # Identify knowledge gaps
 gaps = self._identify_gaps(findings, validated_facts, conflicts)

 # Generate recommendations
 recommendations = self._generate_recommendations(
 question, findings, gaps
 )

 # Calculate completeness
 completeness = self._calculate_completeness(sub_questions, findings)

 # Calculate overall confidence
 confidence = self._calculate_confidence(validated_facts)

 # Assemble final report
 report = self._assemble_report(
 question=question,
 executive_summary=exec_summary,
 detailed_findings=detailed_findings,
 insights=insights,
 gaps=gaps,
 recommendations=recommendations,
 confidence=confidence,
 completeness=completeness
 )

 print(f" Report generated ({len(report)} characters)")
 print(f" Confidence: {confidence:.2f}")
 print(f" Completeness: {completeness:.1%}")

 return {
 "report": report,
 "executive_summary": exec_summary,
 "confidence": confidence,
 "completeness": completeness,
 "insights": insights,
 "gaps": gaps,
 "recommendations": recommendations
 }

 def _generate_executive_summary(
 self,
 question: str,
 findings: List[Dict[str, Any]],
 validated_facts: List[Dict[str, Any]]
 ) -> str:
 """Generate executive summary."""
 findings_text = self._format_findings_summary(findings[:5])

 prompt = f"""Research Question: {question}

Key Findings:
{findings_text}

Validated Facts: {len(validated_facts)}

Write a concise executive summary (150-200 words) that:
1. States the research question
2. Summarizes main findings
3. Highlights key conclusions
4. Mentions overall confidence level

Use clear, professional language.
"""

 response = llm.invoke([
 SystemMessage(content=self.system_prompt),
 HumanMessage(content=prompt)
 ])

 return response.content.strip()

 def _generate_detailed_findings(
 self,
 sub_questions: List[Dict[str, Any]],
 findings: List[Dict[str, Any]],
 validated_facts: List[Dict[str, Any]]
 ) -> str:
 """Generate detailed findings section."""
 sections = []

 for sq in sub_questions:
 sq_id = sq["id"]

 # Get findings for this sub-question
 sq_findings = [f for f in findings if f.get("sub_question_id") == sq_id]

 if not sq_findings:
 continue

 # Get validated facts for this sub-question
 sq_facts = [f for f in validated_facts if f.get("sub_question_id") == sq_id]

 # Generate section
 section = self._generate_finding_section(sq, sq_findings, sq_facts)
 sections.append(section)

 return "\n\n".join(sections)

 def _generate_finding_section(
 self,
 sub_question: Dict[str, Any],
 findings: List[Dict[str, Any]],
 facts: List[Dict[str, Any]]
 ) -> str:
 """Generate a section for one sub-question."""
 findings_text = "\n".join([f.get("finding", "")[:300] for f in findings])

 prompt = f"""Sub-question: {sub_question['question']}

Findings:
{findings_text}

Validated Facts: {len(facts)}

Write a detailed findings section (2-3 paragraphs) that:
1. Addresses the sub-question
2. Presents evidence from findings
3. Highlights key facts and data
4. Draws conclusions

Be comprehensive but concise.
"""

 response = llm.invoke([
 SystemMessage(content=self.system_prompt),
 HumanMessage(content=prompt)
 ])

 return f"## {sub_question['question']}\n\n{response.content.strip()}"

 def _generate_insights(
 self,
 findings: List[Dict[str, Any]],
 validated_facts: List[Dict[str, Any]]
 ) -> List[str]:
 """Generate key insights from research."""
 findings_summary = self._format_findings_summary(findings)

 prompt = f"""Research Findings:
{findings_summary}

Total Validated Facts: {len(validated_facts)}

Identify 3-5 key insights or patterns from this research.

These should be:
- High-level takeaways
- Patterns or trends identified
- Important implications
- Surprising or notable findings

Format as a numbered list.
"""

 response = llm.invoke([
 SystemMessage(content=self.system_prompt),
 HumanMessage(content=prompt)
 ])

 insights = self._parse_list_items(response.content)
 return insights[:5]

 def _identify_gaps(
 self,
 findings: List[Dict[str, Any]],
 validated_facts: List[Dict[str, Any]],
 conflicts: List[Dict[str, Any]] = None
 ) -> List[str]:
 """Identify knowledge gaps."""
 gaps = []

 # Check for low-confidence areas
 low_conf_findings = [f for f in findings if f.get("confidence", 1.0) < 0.6]
 if low_conf_findings:
 gaps.append(f"Low confidence in {len(low_conf_findings)} findings - need more evidence")

 # Check for conflicts
 if conflicts and len(conflicts) > 0:
 gaps.append(f"{len(conflicts)} conflicting claims need resolution")

 # Check validation rate
 validation_rate = len(validated_facts) / max(len(findings), 1)
 if validation_rate < 0.7:
 gaps.append(f"Only {validation_rate:.0%} of findings validated - need better sources")

 # Add up to 5 gaps total
 return gaps[:5]

 def _generate_recommendations(
 self,
 question: str,
 findings: List[Dict[str, Any]],
 gaps: List[str]
 ) -> List[str]:
 """Generate research recommendations."""
 gaps_text = "\n".join([f"- {gap}" for gap in gaps]) if gaps else "None identified"

 prompt = f"""Research Question: {question}

Findings Summary: {len(findings)} findings collected

Knowledge Gaps:
{gaps_text}

Based on this research, provide 2-4 recommendations for:
1. Further research areas
2. How to address knowledge gaps
3. Actions that could be taken based on findings

Format as a numbered list.
"""

 response = llm.invoke([
 SystemMessage(content=self.system_prompt),
 HumanMessage(content=prompt)
 ])

 recommendations = self._parse_list_items(response.content)
 return recommendations[:4]

 def _calculate_completeness(
 self,
 sub_questions: List[Dict[str, Any]],
 findings: List[Dict[str, Any]]
 ) -> float:
 """Calculate research completeness (0-1)."""
 if not sub_questions:
 return 0.0

 # Count how many sub-questions have findings
 answered = 0
 for sq in sub_questions:
 sq_findings = [f for f in findings if f.get("sub_question_id") == sq["id"]]
 if sq_findings:
 answered += 1

 return answered / len(sub_questions)

 def _calculate_confidence(self, validated_facts: List[Dict[str, Any]]) -> float:
 """Calculate overall confidence score."""
 if not validated_facts:
 return 0.5

 # Average confidence of validated facts
 total_conf = sum(f.get("confidence", 0.5) for f in validated_facts)
 return total_conf / len(validated_facts)

 def _assemble_report(
 self,
 question: str,
 executive_summary: str,
 detailed_findings: str,
 insights: List[str],
 gaps: List[str],
 recommendations: List[str],
 confidence: float,
 completeness: float
 ) -> str:
 """Assemble final research report."""
 report_parts = [
 f"# Research Report: {question}",
 "",
 "## Executive Summary",
 "",
 executive_summary,
 "",
 "## Detailed Findings",
 "",
 detailed_findings,
 "",
 "## Key Insights",
 "",
 self._format_list(insights),
 "",
 "## Confidence Assessment",
 "",
 f"- Overall Confidence Score: {confidence:.2f}/1.00",
 f"- Research Completeness: {completeness:.1%}",
 "",
 "## Knowledge Gaps",
 "",
 self._format_list(gaps) if gaps else "No significant knowledge gaps identified.",
 "",
 "## Recommendations",
 "",
 self._format_list(recommendations),
 "",
 "---",
 "",
 f"*Report generated by Deep Research Agent System*"
 ]

 return "\n".join(report_parts)

 def _format_findings_summary(self, findings: List[Dict[str, Any]]) -> str:
 """Format findings for summary."""
 if not findings:
 return "No findings available."

 formatted = []
 for i, finding in enumerate(findings, 1):
 text = finding.get("finding", "")[:200]
 formatted.append(f"{i}. {text}...")

 return "\n".join(formatted)

 def _format_list(self, items: List[str]) -> str:
 """Format list items."""
 if not items:
 return "None identified."

 return "\n".join([f"{i}. {item}" for i, item in enumerate(items, 1)])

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


# Node function for LangGraph
def synthesizer_node(state: Dict[str, Any]) -> Dict[str, Any]:
 """
 Synthesizer node for LangGraph workflow.

 Args:
 state: Current research state

 Returns:
 Updated state with final report
 """
 synthesizer = SynthesizerAgent()

 question = state["question"]
 sub_questions = state.get("sub_questions", [])
 findings = state.get("findings", [])
 validated_facts = state.get("validated_facts", [])
 sources = state.get("sources", [])
 conflicts = state.get("conflicting_info", [])

 print(f"\n SYNTHESIZER: Creating comprehensive report...")

 start_time = __import__('time').time()

 # Generate report
 result = synthesizer.synthesize(
 question=question,
 sub_questions=sub_questions,
 findings=findings,
 validated_facts=validated_facts,
 sources=sources,
 conflicts=conflicts
 )

 duration = __import__('time').time() - start_time

 print(f"\n RESEARCH COMPLETE!")
 print(f" Final report: {len(result['report'])} characters")
 print(f" Confidence: {result['confidence']:.2f}")
 print(f" Completeness: {result['completeness']:.1%}")

 return {
 "final_report": result["report"],
 "executive_summary": result["executive_summary"],
 "knowledge_gaps": result["gaps"],
 "current_status": "complete",
 "research_steps": [{
 "agent_name": "synthesizer",
 "action": "generate_report",
 "input_data": f"{len(findings)} findings",
 "output_data": f"Report generated ({len(result['report'])} chars)",
 "timestamp": __import__('time').time(),
 "duration": duration,
 "metadata": {
 "confidence": result["confidence"],
 "completeness": result["completeness"],
 "insights_count": len(result["insights"]),
 "gaps_count": len(result["gaps"])
 }
 }]
 }

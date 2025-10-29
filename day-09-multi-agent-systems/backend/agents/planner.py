"""
Planner Agent for query decomposition.
"""
import sys
import os
from typing import List, Dict, Any
import re

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', '..', '..'))
from llm_config import load_llm
from langchain.schema import SystemMessage, HumanMessage

llm = load_llm()


class PlannerAgent:
 """Decomposes complex research questions into sub-questions."""

 def __init__(self):
 self.name = "planner"
 self.system_prompt = """You are a Research Planning Expert.

Your job is to decompose complex research questions into specific, answerable sub-questions.

Guidelines:
1. Create 3-5 focused, specific sub-questions
2. Ensure comprehensive coverage of the main topic
3. Order by logical sequence (fundamentals → specifics → implications)
4. Make questions answerable through research
5. Avoid overly broad or vague questions

Format your response as a numbered list:
1. [Sub-question 1]
2. [Sub-question 2]
...

Example:
Question: "What is the impact of AI on healthcare?"

Sub-questions:
1. What are the current AI applications being used in healthcare?
2. What clinical outcomes data exists for AI-assisted treatments?
3. What is the economic impact and cost savings from AI in healthcare?
4. What are the main ethical considerations and concerns?
5. What are the future trends and predictions for AI in healthcare?
"""

 def decompose(self, question: str, depth: str = "medium") -> List[Dict[str, Any]]:
 """
 Decompose research question into sub-questions.

 Args:
 question: Main research question
 depth: Research depth (shallow/medium/deep)

 Returns:
 List of sub-question dictionaries
 """
 # Adjust number of sub-questions based on depth
 num_questions = {
 "shallow": "2-3",
 "medium": "3-5",
 "deep": "5-7"
 }.get(depth, "3-5")

 prompt = f"""Research Question: {question}

Research Depth: {depth}

Break this into {num_questions} specific sub-questions that together
would comprehensively answer the main question.

Consider:
- What are the fundamentals?
- What are the current developments?
- What are the key challenges?
- What are the future implications?
- What data/evidence is needed?
"""

 response = llm.invoke([
 SystemMessage(content=self.system_prompt),
 HumanMessage(content=prompt)
 ])

 # Parse sub-questions from response
 sub_questions = self._parse_subquestions(response.content)

 # Structure sub-questions
 structured = [
 {
 "id": f"sq_{i+1}",
 "question": q,
 "priority": i + 1,
 "status": "pending"
 }
 for i, q in enumerate(sub_questions)
 ]

 return structured

 def _parse_subquestions(self, content: str) -> List[str]:
 """
 Parse sub-questions from LLM response.

 Args:
 content: LLM response text

 Returns:
 List of sub-question strings
 """
 # Match numbered list items
 patterns = [
 r'^\d+\.\s+(.+)$', # "1. Question"
 r'^-\s+(.+)$', # "- Question"
 r'^\*\s+(.+)$', # "* Question"
 ]

 questions = []
 lines = content.strip().split('\n')

 for line in lines:
 line = line.strip()
 for pattern in patterns:
 match = re.match(pattern, line, re.MULTILINE)
 if match:
 question = match.group(1).strip()
 # Clean up any markdown formatting
 question = question.replace('**', '').replace('__', '')
 if question and len(question) > 10: # Filter out very short lines
 questions.append(question)
 break

 # Fallback: if no structured list found, split by periods
 if not questions:
 # Try splitting by sentence
 sentences = content.split('?')
 questions = [
 s.strip() + '?'
 for s in sentences
 if len(s.strip()) > 20
 ][:5]

 return questions

 def refine_subquestions(
 self,
 original_question: str,
 sub_questions: List[Dict[str, Any]],
 research_so_far: List[Dict[str, Any]]
 ) -> List[Dict[str, Any]]:
 """
 Refine sub-questions based on initial research findings.

 Args:
 original_question: Original research question
 sub_questions: Current sub-questions
 research_so_far: Findings from initial research

 Returns:
 Refined or additional sub-questions
 """
 prompt = f"""Original Question: {original_question}

Current Sub-questions:
{self._format_subquestions(sub_questions)}

Initial Research Findings:
{self._format_findings(research_so_far)}

Based on the initial findings, are there any:
1. Missing aspects that should be explored?
2. Questions that need to be refined or split?
3. New questions that emerged from the findings?

Provide 1-3 additional or refined sub-questions to improve research coverage.
"""

 response = llm.invoke([
 SystemMessage(content=self.system_prompt),
 HumanMessage(content=prompt)
 ])

 new_questions = self._parse_subquestions(response.content)

 # Structure new questions
 next_id = len(sub_questions) + 1
 structured = [
 {
 "id": f"sq_{next_id + i}",
 "question": q,
 "priority": next_id + i,
 "status": "pending"
 }
 for i, q in enumerate(new_questions)
 ]

 return structured

 def _format_subquestions(self, sub_questions: List[Dict[str, Any]]) -> str:
 """Format sub-questions for display."""
 return "\n".join([
 f"{sq['priority']}. {sq['question']}"
 for sq in sub_questions
 ])

 def _format_findings(self, findings: List[Dict[str, Any]]) -> str:
 """Format findings for display."""
 if not findings:
 return "No findings yet."

 return "\n\n".join([
 f"Finding {i+1}: {f.get('finding', str(f))[:200]}..."
 for i, f in enumerate(findings[:3]) # Show first 3
 ])


# Node function for LangGraph
def planner_node(state: Dict[str, Any]) -> Dict[str, Any]:
 """
 Planner node for LangGraph workflow.

 Args:
 state: Current research state

 Returns:
 Updated state with sub-questions
 """
 planner = PlannerAgent()

 question = state["question"]
 depth = state.get("depth", "medium")

 print(f"\n PLANNER: Decomposing question into sub-questions...")

 sub_questions = planner.decompose(question, depth)

 print(f" Generated {len(sub_questions)} sub-questions:")
 for sq in sub_questions:
 print(f" {sq['priority']}. {sq['question']}")

 return {
 "sub_questions": sub_questions,
 "current_status": "planning_complete",
 "research_steps": [{
 "agent_name": "planner",
 "action": "decompose_question",
 "input_data": question,
 "output_data": f"Generated {len(sub_questions)} sub-questions",
 "timestamp": __import__('time').time(),
 "duration": 0.0,
 "metadata": {"depth": depth}
 }]
 }

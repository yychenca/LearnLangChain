"""
LangGraph implementation for Deep Research Agent System.
Conducts comprehensive, multi-step research with iterative deepening.
"""
import sys
import os
from typing import TypedDict, Annotated, Literal, Dict, Any
import operator
import time

# Add parent directory to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', '..'))

from langgraph.graph import StateGraph, END
from langgraph.checkpoint.sqlite import SqliteSaver

# Import our agents
from agents.planner import planner_node
from agents.web_search import research_node
from agents.validator import validator_node, ValidatorAgent
from agents.synthesizer import synthesizer_node


# ============================================================================
# STATE DEFINITION
# ============================================================================

class DeepResearchState(TypedDict):
 """State for deep research workflow."""
 # Input
 question: str
 depth: str # shallow, medium, deep
 max_iterations: int

 # Planning
 sub_questions: Annotated[list, operator.add]

 # Research
 findings: Annotated[list, operator.add]
 sources: Annotated[list, operator.add]

 # Validation
 validated_facts: list
 conflicting_info: list
 confidence_scores: dict

 # Iteration
 iteration_count: int
 knowledge_gaps: list
 follow_up_questions: list

 # Output
 executive_summary: str
 final_report: str
 citations: list

 # Tracking
 research_steps: Annotated[list, operator.add]
 current_status: str


# ============================================================================
# NODE FUNCTIONS (using imported agents)
# ============================================================================

# Planner, Research, Validator, and Synthesizer nodes are imported from agents
# We just need to define Gap Analysis and Follow-up nodes

def gap_analysis_node(state: DeepResearchState) -> DeepResearchState:
 """
 Analyze knowledge gaps and decide if more research is needed.

 Args:
 state: Current research state

 Returns:
 Updated state with gap analysis
 """
 validator = ValidatorAgent()

 findings = state.get("findings", [])
 sub_questions = state.get("sub_questions", [])
 validated_facts = state.get("validated_facts", [])

 print(f"\n GAP ANALYSIS: Identifying knowledge gaps...")

 start_time = time.time()

 # Identify gaps
 gaps = validator.identify_knowledge_gaps(findings, sub_questions, validated_facts)

 duration = time.time() - start_time

 print(f" Found {len(gaps)} knowledge gaps")
 for i, gap in enumerate(gaps, 1):
 print(f" {i}. {gap}")

 # Increment iteration count
 iteration = state.get("iteration_count", 0) + 1

 return {
 "knowledge_gaps": gaps,
 "iteration_count": iteration,
 "current_status": "gap_analysis_complete",
 "research_steps": [{
 "agent_name": "gap_analyzer",
 "action": "identify_gaps",
 "input_data": f"{len(findings)} findings, {len(validated_facts)} validated",
 "output_data": f"{len(gaps)} gaps identified",
 "timestamp": time.time(),
 "duration": duration,
 "metadata": {"iteration": iteration}
 }]
 }


def follow_up_node(state: DeepResearchState) -> DeepResearchState:
 """
 Generate follow-up research questions based on gaps.

 Args:
 state: Current research state

 Returns:
 Updated state with follow-up questions
 """
 from agents.planner import PlannerAgent

 planner = PlannerAgent()
 gaps = state.get("knowledge_gaps", [])
 original_question = state["question"]
 current_findings = state.get("findings", [])

 print(f"\n FOLLOW-UP: Generating additional research questions...")

 # Generate follow-up questions based on gaps
 follow_ups = []

 for gap in gaps[:3]: # Limit to top 3 gaps
 # Convert gap into a research question
 follow_up_q = {
 "id": f"followup_{len(state.get('sub_questions', []))}",
 "question": gap if gap.endswith('?') else f"How can we address: {gap}?",
 "priority": 99, # Lower priority than original
 "status": "pending"
 }
 follow_ups.append(follow_up_q)

 print(f" Generated {len(follow_ups)} follow-up questions")

 # Reset sub-question statuses to pending for follow-up research
 for sq in state.get("sub_questions", []):
 if sq["id"].startswith("followup"):
 sq["status"] = "pending"

 return {
 "sub_questions": follow_ups,
 "follow_up_questions": [fq["question"] for fq in follow_ups],
 "current_status": "follow_up_generated",
 "research_steps": [{
 "agent_name": "follow_up_generator",
 "action": "generate_follow_ups",
 "input_data": f"{len(gaps)} gaps",
 "output_data": f"{len(follow_ups)} follow-up questions",
 "timestamp": time.time(),
 "duration": 0.0,
 "metadata": {"gaps_count": len(gaps)}
 }]
 }


# ============================================================================
# ROUTING FUNCTIONS
# ============================================================================

def should_continue_research(state: DeepResearchState) -> Literal["follow_up", "synthesize"]:
 """
 Decide whether to continue research or synthesize final report.

 Args:
 state: Current research state

 Returns:
 Next node to execute
 """
 iteration = state.get("iteration_count", 0)
 max_iter = state.get("max_iterations", 3)
 gaps = state.get("knowledge_gaps", [])
 confidence = state.get("confidence_scores", {}).get("overall", 0)

 print(f"\n DECISION: Iteration {iteration}/{max_iter}, Confidence: {confidence:.2f}, Gaps: {len(gaps)}")

 # Stop if max iterations reached
 if iteration >= max_iter:
 print(" → Max iterations reached. Proceeding to synthesis.")
 return "synthesize"

 # Continue if significant gaps and low confidence
 if len(gaps) > 2 and confidence < 0.7:
 print(" → Significant gaps found. Conducting follow-up research.")
 return "follow_up"

 # Otherwise synthesize
 print(" → Sufficient information gathered. Proceeding to synthesis.")
 return "synthesize"


# ============================================================================
# GRAPH CONSTRUCTION
# ============================================================================

def create_deep_research_graph():
 """
 Create deep research workflow.

 Workflow:
 1. Planner: Decompose question into sub-questions
 2. Research: Search for information on each sub-question
 3. Validate: Cross-check facts and identify conflicts
 4. Gap Analysis: Identify missing information
 5. Conditional: Follow-up research OR Synthesis
 6. [CYCLE] Follow-up → Research (if needed)
 7. Synthesize: Generate comprehensive report

 Returns:
 Compiled LangGraph workflow
 """
 workflow = StateGraph(DeepResearchState)

 # Add nodes
 workflow.add_node("planner", planner_node)
 workflow.add_node("research", research_node)
 workflow.add_node("validate", validator_node)
 workflow.add_node("gap_analysis", gap_analysis_node)
 workflow.add_node("follow_up", follow_up_node)
 workflow.add_node("synthesize", synthesizer_node)

 # Entry point
 workflow.set_entry_point("planner")

 # Linear flow through initial research
 workflow.add_edge("planner", "research")
 workflow.add_edge("research", "validate")
 workflow.add_edge("validate", "gap_analysis")

 # Conditional: iterate or synthesize
 workflow.add_conditional_edges(
 "gap_analysis",
 should_continue_research,
 {
 "follow_up": "follow_up", # Need more research
 "synthesize": "synthesize" # Sufficient information
 }
 )

 # CYCLE: follow-up back to research
 workflow.add_edge("follow_up", "research")

 # End
 workflow.add_edge("synthesize", END)

 # Compile with checkpointing
 checkpointer = SqliteSaver.from_conn_string("deep_research.db")

 return workflow.compile(checkpointer=checkpointer)


# Create workflow instance
research_app = create_deep_research_graph()


# ============================================================================
# HELPER FUNCTIONS
# ============================================================================

def conduct_research(
 question: str,
 research_id: str,
 depth: str = "medium",
 max_iterations: int = 3
) -> Dict[str, Any]:
 """
 Conduct deep research on a question.

 Args:
 question: Research question
 research_id: Unique research identifier
 depth: Research depth (shallow/medium/deep)
 max_iterations: Maximum research iterations

 Returns:
 Research results dictionary
 """
 start_time = time.time()

 print("=" * 70)
 print(f" DEEP RESEARCH AGENT SYSTEM")
 print("=" * 70)
 print(f"Question: {question}")
 print(f"Depth: {depth}")
 print(f"Max Iterations: {max_iterations}")
 print("=" * 70)

 # Initialize state
 state = {
 "question": question,
 "depth": depth,
 "max_iterations": max_iterations,
 "iteration_count": 0,
 "knowledge_gaps": [],
 "follow_up_questions": [],
 "validated_facts": [],
 "conflicting_info": [],
 "confidence_scores": {"overall": 0.5},
 "current_status": "initializing"
 }

 config = {"configurable": {"thread_id": research_id}}

 # Execute research workflow
 try:
 result = research_app.invoke(state, config)

 # Calculate total duration
 total_duration = time.time() - start_time

 # Get citations (unique sources)
 from agents.citation_manager import CitationManager
 citation_mgr = CitationManager(style="APA")
 citation_mgr.add_sources(result.get("sources", []))
 citations = citation_mgr.format_citations()

 print("\n" + "=" * 70)
 print(" RESEARCH COMPLETE!")
 print("=" * 70)
 print(f"Total Duration: {total_duration:.2f}s")
 print(f"Iterations: {result.get('iteration_count', 0)}")
 print(f"Sources Found: {len(result.get('sources', []))}")
 print(f"Findings: {len(result.get('findings', []))}")
 print(f"Validated Facts: {len(result.get('validated_facts', []))}")
 print(f"Citations: {len(citations)}")
 print("=" * 70)

 return {
 "research_id": research_id,
 "question": question,
 "executive_summary": result.get("executive_summary", ""),
 "final_report": result.get("final_report", ""),
 "findings": result.get("findings", []),
 "sources": result.get("sources", []),
 "citations": citations,
 "validated_facts": result.get("validated_facts", []),
 "knowledge_gaps": result.get("knowledge_gaps", []),
 "confidence_score": result.get("confidence_scores", {}).get("overall", 0.5),
 "research_steps": result.get("research_steps", []),
 "iterations": result.get("iteration_count", 0),
 "total_duration": total_duration,
 "success": True
 }

 except Exception as e:
 print(f"\n ERROR: {e}")
 import traceback
 traceback.print_exc()

 return {
 "research_id": research_id,
 "question": question,
 "executive_summary": f"Research failed: {str(e)}",
 "final_report": f"Error during research: {str(e)}",
 "findings": [],
 "sources": [],
 "citations": [],
 "validated_facts": [],
 "knowledge_gaps": [],
 "confidence_score": 0.0,
 "research_steps": [],
 "iterations": 0,
 "total_duration": time.time() - start_time,
 "success": False,
 "error": str(e)
 }


def get_research_status(research_id: str) -> Dict[str, Any]:
 """
 Get current status of research.

 Args:
 research_id: Research identifier

 Returns:
 Status dictionary
 """
 config = {"configurable": {"thread_id": research_id}}

 try:
 state = research_app.get_state(config)

 if not state or not state.values:
 return {
 "research_id": research_id,
 "status": "not_found",
 "progress": 0.0,
 "current_step": "Unknown"
 }

 values = state.values

 # Calculate progress
 iteration = values.get("iteration_count", 0)
 max_iter = values.get("max_iterations", 3)
 progress = min(iteration / max_iter, 1.0)

 return {
 "research_id": research_id,
 "status": values.get("current_status", "unknown"),
 "progress": progress,
 "current_step": values.get("current_status", "Unknown"),
 "sub_questions": values.get("sub_questions", []),
 "findings_count": len(values.get("findings", [])),
 "sources_count": len(values.get("sources", [])),
 "iteration": iteration,
 "max_iterations": max_iter
 }

 except Exception as e:
 return {
 "research_id": research_id,
 "status": "error",
 "progress": 0.0,
 "current_step": f"Error: {e}"
 }


# ============================================================================
# TESTING
# ============================================================================

if __name__ == "__main__":
 # Test the deep research system
 print("\n Testing Deep Research Agent System\n")

 # Test research question
 test_question = "What are the latest developments in renewable energy storage?"

 result = conduct_research(
 question=test_question,
 research_id="test_research_001",
 depth="medium",
 max_iterations=2
 )

 if result["success"]:
 print("\n" + "=" * 70)
 print("EXECUTIVE SUMMARY")
 print("=" * 70)
 print(result["executive_summary"])

 print("\n" + "=" * 70)
 print("KEY METRICS")
 print("=" * 70)
 print(f"Confidence Score: {result['confidence_score']:.2f}")
 print(f"Total Findings: {len(result['findings'])}")
 print(f"Total Sources: {len(result['sources'])}")
 print(f"Iterations: {result['iterations']}")
 print(f"Duration: {result['total_duration']:.2f}s")

 if result["knowledge_gaps"]:
 print("\n" + "=" * 70)
 print("KNOWLEDGE GAPS")
 print("=" * 70)
 for i, gap in enumerate(result["knowledge_gaps"], 1):
 print(f"{i}. {gap}")

 print("\n" + "=" * 70)
 print("CITATIONS")
 print("=" * 70)
 for i, citation in enumerate(result["citations"][:5], 1):
 print(f"{i}. {citation}")

 print("\n Test complete!")
 else:
 print(f"\n Test failed: {result.get('error', 'Unknown error')}")

"""
Specialized agents for multi-agent collaboration system.
"""
import sys
import os
from typing import Dict, Any, List
import time

# Add parent directory to path for llm_config import
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', '..'))

from llm_config import load_llm
from langchain.schema import SystemMessage, HumanMessage, AIMessage


# Load LLM
llm = load_llm()


class BaseAgent:
    """Base class for all agents."""

    def __init__(self, name: str, role: str):
        self.name = name
        self.role = role
        self.tasks_completed = 0
        self.total_duration = 0.0

    def execute(self, input_data: str, context: Dict[str, Any] = None) -> Dict[str, Any]:
        """Execute agent task. Override in subclasses."""
        raise NotImplementedError

    def _record_execution(self, duration: float):
        """Record execution metrics."""
        self.tasks_completed += 1
        self.total_duration += duration

    def get_stats(self) -> Dict[str, Any]:
        """Get agent statistics."""
        avg_duration = self.total_duration / self.tasks_completed if self.tasks_completed > 0 else 0
        return {
            "name": self.name,
            "role": self.role,
            "tasks_completed": self.tasks_completed,
            "avg_duration": avg_duration
        }


class ResearchAgent(BaseAgent):
    """Agent specialized in research and information gathering."""

    def __init__(self):
        super().__init__("research", "Research Specialist")
        self.system_prompt = """You are a Research Specialist with expertise in:
- Gathering relevant information on any topic
- Fact-checking and verification
- Synthesizing information from multiple sources
- Identifying key points and insights
- Providing comprehensive, accurate research

Guidelines:
- Be thorough and factual
- Cite sources when possible
- Organize information clearly
- Focus on relevance and accuracy
- Provide context and background

Output format:
- Key Facts: [bullet points]
- Background: [context]
- Important Details: [specific information]
- Sources: [if applicable]
"""

    def execute(self, input_data: str, context: Dict[str, Any] = None) -> Dict[str, Any]:
        """Research the given topic."""
        start_time = time.time()

        messages = [
            SystemMessage(content=self.system_prompt),
            HumanMessage(content=f"Research this topic thoroughly:\n\n{input_data}")
        ]

        # Add context if available
        if context and context.get("additional_info"):
            messages.append(HumanMessage(content=f"Additional context: {context['additional_info']}"))

        # Get research from LLM
        response = llm.invoke(messages)
        research_output = response.content

        duration = time.time() - start_time
        self._record_execution(duration)

        return {
            "output": research_output,
            "duration": duration,
            "agent": self.name,
            "action": "research_complete",
            "metadata": {
                "word_count": len(research_output.split()),
                "research_quality": "high"  # Could be calculated
            }
        }


class WriterAgent(BaseAgent):
    """Agent specialized in content creation and writing."""

    def __init__(self):
        super().__init__("writer", "Content Writer")
        self.system_prompt = """You are a professional Content Writer with expertise in:
- Creating engaging, well-structured content
- Adapting tone and style to audience
- Clear and compelling writing
- Proper grammar and formatting
- Storytelling and narrative flow

Guidelines:
- Write clearly and engagingly
- Use proper structure (intro, body, conclusion)
- Maintain consistent tone
- Include examples when helpful
- Make content accessible

Output format:
- Well-structured content with clear sections
- Engaging introduction
- Informative body paragraphs
- Strong conclusion
"""

    def execute(self, input_data: str, context: Dict[str, Any] = None) -> Dict[str, Any]:
        """Write content based on input/research."""
        start_time = time.time()

        # Build context-aware prompt
        prompt = f"Write high-quality content for:\n\n{input_data}"

        if context:
            if context.get("research_results"):
                prompt += f"\n\nBased on this research:\n{context['research_results']}"
            if context.get("feedback"):
                prompt += f"\n\nIncorporate this feedback:\n{context['feedback']}"
            if context.get("task_type"):
                prompt += f"\n\nContent type: {context['task_type']}"

        messages = [
            SystemMessage(content=self.system_prompt),
            HumanMessage(content=prompt)
        ]

        # Generate content
        response = llm.invoke(messages)
        content_output = response.content

        duration = time.time() - start_time
        self._record_execution(duration)

        return {
            "output": content_output,
            "duration": duration,
            "agent": self.name,
            "action": "content_created",
            "metadata": {
                "word_count": len(content_output.split()),
                "has_structure": self._check_structure(content_output)
            }
        }

    def _check_structure(self, content: str) -> bool:
        """Check if content has proper structure."""
        paragraphs = content.split('\n\n')
        return len(paragraphs) >= 3  # Intro, body, conclusion


class CriticAgent(BaseAgent):
    """Agent specialized in reviewing and providing feedback."""

    def __init__(self):
        super().__init__("critic", "Quality Critic")
        self.system_prompt = """You are a Quality Critic with expertise in:
- Evaluating content quality and accuracy
- Identifying errors and inconsistencies
- Providing constructive feedback
- Suggesting specific improvements
- Assessing clarity and coherence

Guidelines:
- Be constructive, not destructive
- Provide specific, actionable feedback
- Highlight both strengths and weaknesses
- Focus on substance, not just style
- Rate quality objectively

Output format:
- Overall Assessment: [summary]
- Strengths: [bullet points]
- Areas for Improvement: [bullet points]
- Specific Suggestions: [detailed feedback]
- Quality Score: [0-10]
"""

    def execute(self, input_data: str, context: Dict[str, Any] = None) -> Dict[str, Any]:
        """Review and critique the given content."""
        start_time = time.time()

        prompt = f"Review this content and provide detailed, constructive feedback:\n\n{input_data}"

        if context and context.get("original_task"):
            prompt += f"\n\nOriginal task: {context['original_task']}"

        messages = [
            SystemMessage(content=self.system_prompt),
            HumanMessage(content=prompt)
        ]

        # Get feedback
        response = llm.invoke(messages)
        feedback_output = response.content

        # Extract quality score if mentioned
        quality_score = self._extract_quality_score(feedback_output)

        duration = time.time() - start_time
        self._record_execution(duration)

        return {
            "output": feedback_output,
            "duration": duration,
            "agent": self.name,
            "action": "review_complete",
            "metadata": {
                "quality_score": quality_score,
                "requires_revision": quality_score < 8.0 if quality_score else True
            }
        }

    def _extract_quality_score(self, feedback: str) -> float:
        """Try to extract quality score from feedback."""
        # Look for patterns like "Quality Score: 8/10" or "Score: 8"
        import re
        patterns = [
            r'quality score[:\s]+(\d+(?:\.\d+)?)/10',
            r'score[:\s]+(\d+(?:\.\d+)?)/10',
            r'rating[:\s]+(\d+(?:\.\d+)?)/10'
        ]

        for pattern in patterns:
            match = re.search(pattern, feedback.lower())
            if match:
                return float(match.group(1))

        return 7.5  # Default score


class CoordinatorAgent(BaseAgent):
    """Agent that coordinates other agents."""

    def __init__(self):
        super().__init__("coordinator", "Team Coordinator")
        self.system_prompt = """You are a Team Coordinator responsible for:
- Planning task execution strategy
- Deciding which agents to involve
- Determining task completion criteria
- Coordinating agent handoffs
- Making final decisions

Guidelines:
- Consider task complexity
- Optimize agent utilization
- Ensure quality standards
- Manage iterations efficiently
- Make clear decisions
"""

    def execute(self, input_data: str, context: Dict[str, Any] = None) -> Dict[str, Any]:
        """Coordinate agent collaboration."""
        start_time = time.time()

        # Analyze task and determine strategy
        messages = [
            SystemMessage(content=self.system_prompt),
            HumanMessage(content=f"""Analyze this task and create an execution plan:

Task: {input_data}

Provide:
1. Task Type (research, content, code, analysis)
2. Required Agents (in order)
3. Expected Iterations
4. Success Criteria
""")
        ]

        response = llm.invoke(messages)
        plan_output = response.content

        duration = time.time() - start_time
        self._record_execution(duration)

        return {
            "output": plan_output,
            "duration": duration,
            "agent": self.name,
            "action": "plan_created",
            "metadata": {
                "plan_type": "execution_strategy"
            }
        }


class SynthesizerAgent(BaseAgent):
    """Agent that synthesizes outputs from multiple agents."""

    def __init__(self):
        super().__init__("synthesizer", "Result Synthesizer")
        self.system_prompt = """You are a Result Synthesizer responsible for:
- Combining outputs from multiple agents
- Creating cohesive final results
- Resolving conflicts between agent outputs
- Ensuring consistency and quality
- Producing polished deliverables

Guidelines:
- Maintain the best elements from all inputs
- Ensure logical flow and coherence
- Remove redundancy
- Enhance clarity
- Produce professional output
"""

    def execute(self, input_data: str, context: Dict[str, Any] = None) -> Dict[str, Any]:
        """Synthesize results from multiple agents."""
        start_time = time.time()

        # Combine all agent outputs
        prompt = f"Synthesize these agent outputs into a final, polished result:\n\n{input_data}"

        if context and context.get("agent_outputs"):
            for agent_name, output in context["agent_outputs"].items():
                prompt += f"\n\n{agent_name} output:\n{output}"

        messages = [
            SystemMessage(content=self.system_prompt),
            HumanMessage(content=prompt)
        ]

        response = llm.invoke(messages)
        final_output = response.content

        duration = time.time() - start_time
        self._record_execution(duration)

        return {
            "output": final_output,
            "duration": duration,
            "agent": self.name,
            "action": "synthesis_complete",
            "metadata": {
                "sources_count": len(context.get("agent_outputs", {}))
            }
        }


class CoderAgent(BaseAgent):
    """Agent specialized in code generation."""

    def __init__(self):
        super().__init__("coder", "Code Developer")
        self.system_prompt = """You are an expert Software Developer with expertise in:
- Writing clean, efficient code
- Following best practices
- Proper error handling
- Code documentation
- Testing considerations

Guidelines:
- Write readable, maintainable code
- Include comments and docstrings
- Handle edge cases
- Follow language conventions
- Consider performance

Output format:
- Well-commented code
- Function/class documentation
- Example usage if applicable
"""

    def execute(self, input_data: str, context: Dict[str, Any] = None) -> Dict[str, Any]:
        """Generate code based on requirements."""
        start_time = time.time()

        messages = [
            SystemMessage(content=self.system_prompt),
            HumanMessage(content=f"Write code for:\n\n{input_data}")
        ]

        response = llm.invoke(messages)
        code_output = response.content

        duration = time.time() - start_time
        self._record_execution(duration)

        return {
            "output": code_output,
            "duration": duration,
            "agent": self.name,
            "action": "code_generated",
            "metadata": {
                "lines_of_code": len(code_output.split('\n')),
                "has_documentation": "def " in code_output or "class " in code_output
            }
        }


class AnalystAgent(BaseAgent):
    """Agent specialized in data analysis and insights."""

    def __init__(self):
        super().__init__("analyst", "Data Analyst")
        self.system_prompt = """You are a Data Analyst with expertise in:
- Analyzing data and identifying patterns
- Drawing insights and conclusions
- Making data-driven recommendations
- Clear data visualization concepts
- Statistical reasoning

Guidelines:
- Be objective and data-driven
- Identify key trends and patterns
- Provide actionable insights
- Explain methodology
- Support conclusions with evidence
"""

    def execute(self, input_data: str, context: Dict[str, Any] = None) -> Dict[str, Any]:
        """Analyze data and provide insights."""
        start_time = time.time()

        messages = [
            SystemMessage(content=self.system_prompt),
            HumanMessage(content=f"Analyze and provide insights on:\n\n{input_data}")
        ]

        response = llm.invoke(messages)
        analysis_output = response.content

        duration = time.time() - start_time
        self._record_execution(duration)

        return {
            "output": analysis_output,
            "duration": duration,
            "agent": self.name,
            "action": "analysis_complete",
            "metadata": {
                "insight_count": analysis_output.count('•') + analysis_output.count('-')
            }
        }


# Agent Registry
AGENT_REGISTRY = {
    "research": ResearchAgent(),
    "writer": WriterAgent(),
    "critic": CriticAgent(),
    "coordinator": CoordinatorAgent(),
    "synthesizer": SynthesizerAgent(),
    "coder": CoderAgent(),
    "analyst": AnalystAgent()
}


def get_agent(agent_name: str) -> BaseAgent:
    """Get agent by name."""
    return AGENT_REGISTRY.get(agent_name, None)


def list_agents() -> List[Dict[str, Any]]:
    """List all available agents."""
    return [
        {
            "name": agent.name,
            "role": agent.role,
            "capabilities": _get_agent_capabilities(agent)
        }
        for agent in AGENT_REGISTRY.values()
    ]


def _get_agent_capabilities(agent: BaseAgent) -> List[str]:
    """Get agent capabilities based on type."""
    capabilities_map = {
        "research": ["information_gathering", "fact_checking", "synthesis"],
        "writer": ["content_creation", "editing", "formatting"],
        "critic": ["quality_review", "feedback", "scoring"],
        "coordinator": ["planning", "coordination", "decision_making"],
        "synthesizer": ["combining_outputs", "conflict_resolution", "polishing"],
        "coder": ["code_generation", "documentation", "best_practices"],
        "analyst": ["data_analysis", "insights", "recommendations"]
    }
    return capabilities_map.get(agent.name, ["general"])

"""
Streamlit frontend for Multi-Agent Collaboration System.
Visualizes agent collaboration and results.
"""
import streamlit as st
import requests
import json
from datetime import datetime
import time


# ============================================================================
# CONFIGURATION
# ============================================================================

API_URL = "http://localhost:8000"

st.set_page_config(
 page_title="Multi-Agent Collaboration",
 page_icon="",
 layout="wide",
 initial_sidebar_state="expanded"
)


# ============================================================================
# HELPER FUNCTIONS
# ============================================================================

def check_api_health():
 """Check if API is reachable."""
 try:
 response = requests.get(f"{API_URL}/health", timeout=5)
 return response.status_code == 200
 except:
 return False


def collaborate(task: str, task_id: str, task_type: str, max_iterations: int):
 """Submit collaboration request."""
 try:
 payload = {
 "task": task,
 "task_id": task_id,
 "task_type": task_type,
 "max_iterations": max_iterations,
 "priority": "normal",
 "metadata": {}
 }

 response = requests.post(
 f"{API_URL}/collaborate",
 json=payload,
 timeout=120 # Allow up to 2 minutes
 )

 if response.status_code == 200:
 return response.json()
 else:
 return None

 except Exception as e:
 st.error(f"Error: {str(e)}")
 return None


def get_agents():
 """Get list of available agents."""
 try:
 response = requests.get(f"{API_URL}/agents", timeout=10)
 if response.status_code == 200:
 return response.json()
 return None
 except:
 return None


def get_stats():
 """Get system statistics."""
 try:
 response = requests.get(f"{API_URL}/stats", timeout=10)
 if response.status_code == 200:
 return response.json()
 return None
 except:
 return None


# ============================================================================
# SESSION STATE INITIALIZATION
# ============================================================================

if "task_history" not in st.session_state:
 st.session_state.task_history = []

if "current_result" not in st.session_state:
 st.session_state.current_result = None


# ============================================================================
# SIDEBAR
# ============================================================================

with st.sidebar:
 st.title(" Multi-Agent System")

 # API Status
 st.subheader("API Status")
 if check_api_health():
 st.success(" Connected")
 else:
 st.error(" Cannot connect to API")
 st.info("Start backend:\n```bash\ncd backend\npython app.py\n```")

 st.divider()

 # Available Agents
 st.subheader("Available Agents")
 agents_data = get_agents()
 if agents_data:
 for agent in agents_data["agents"]:
 with st.expander(f"{agent['name'].title()} ({agent['role']})"):
 st.caption(f"**Capabilities:**")
 for cap in agent["capabilities"]:
 st.caption(f"• {cap.replace('_', ' ').title()}")
 st.caption(f"**Tasks Completed:** {agent['total_tasks']}")
 if agent['avg_duration'] > 0:
 st.caption(f"**Avg Duration:** {agent['avg_duration']:.1f}s")

 st.divider()

 # Quick Tasks
 st.subheader("Quick Tasks")

 quick_tasks = {
 " Blog Post": {
 "task": "Write a blog post about the future of artificial intelligence",
 "type": "content"
 },
 " Code": {
 "task": "Create a Python function to merge two sorted lists",
 "type": "code"
 },
 " Analysis": {
 "task": "Analyze the benefits and challenges of remote work",
 "type": "analysis"
 },
 " Research": {
 "task": "Research the latest developments in quantum computing",
 "type": "research"
 }
 }

 for label, task_info in quick_tasks.items():
 if st.button(label, use_container_width=True):
 st.session_state.quick_task = task_info

 st.divider()

 # Statistics
 st.subheader(" Statistics")
 if st.button("Refresh Stats", use_container_width=True):
 stats = get_stats()
 if stats and stats["total_tasks"] > 0:
 st.metric("Total Tasks", stats["total_tasks"])
 st.metric("Success Rate", f"{stats['success_rate']:.0%}")
 st.metric("Avg Iterations", f"{stats['avg_iterations']:.1f}")
 st.metric("Avg Duration", f"{stats['avg_duration']:.1f}s")

 if stats["agent_utilization"]:
 st.write("**Agent Usage:**")
 for agent, count in sorted(stats["agent_utilization"].items(), key=lambda x: -x[1]):
 st.write(f"• {agent}: {count}")


# ============================================================================
# MAIN CONTENT
# ============================================================================

st.title("Multi-Agent Collaboration System")
st.caption("Day 9: Agents Working Together")

# Handle quick task selection
if "quick_task" in st.session_state:
 quick_task = st.session_state.pop("quick_task")
 st.session_state.task_input = quick_task["task"]
 st.session_state.task_type = quick_task["type"]
 st.rerun()

# Task Input
st.subheader(" Submit Task")

col1, col2 = st.columns([3, 1])

with col1:
 task_input = st.text_area(
 "Describe your task",
 value=st.session_state.get("task_input", ""),
 placeholder="Example: Write a detailed blog post about renewable energy...",
 height=100
 )

with col2:
 task_type = st.selectbox(
 "Task Type",
 ["content", "code", "analysis", "research"],
 index=["content", "code", "analysis", "research"].index(st.session_state.get("task_type", "content"))
 )

 max_iterations = st.slider(
 "Max Iterations",
 min_value=1,
 max_value=5,
 value=2,
 help="Number of refinement cycles"
 )

 execute_button = st.button(" Execute", type="primary", use_container_width=True)

# Execute Collaboration
if execute_button and task_input:
 task_id = f"task_{int(time.time())}"

 st.divider()
 st.subheader(" Collaboration in Progress...")

 # Progress indicator
 progress_placeholder = st.empty()
 status_placeholder = st.empty()

 with st.spinner("Agents are collaborating..."):
 result = collaborate(task_input, task_id, task_type, max_iterations)

 if result:
 st.session_state.current_result = result
 st.session_state.task_history.append({
 "task": task_input,
 "type": task_type,
 "result": result,
 "timestamp": datetime.now()
 })
 st.success(" Collaboration Complete!")
 st.rerun()

# Display Results
if st.session_state.current_result:
 st.divider()
 result = st.session_state.current_result

 # Summary Metrics
 col1, col2, col3, col4 = st.columns(4)

 with col1:
 st.metric("Agents Used", result["total_agents_used"])

 with col2:
 st.metric("Iterations", result["iterations"])

 with col3:
 st.metric("Duration", f"{result['total_duration']:.1f}s")

 with col4:
 if result.get("quality_score"):
 st.metric("Quality", f"{result['quality_score']:.1f}/10")

 # Agent Collaboration Flow
 st.subheader(" Agent Collaboration Flow")

 for i, step in enumerate(result["agent_steps"], 1):
 agent_name = step["agent_name"]

 # Agent emoji mapping
 emoji_map = {
 "research": "",
 "writer": "",
 "critic": "",
 "synthesizer": "",
 "coder": "",
 "analyst": "",
 "coordinator": ""
 }

 emoji = emoji_map.get(agent_name, "")

 with st.expander(f"{emoji} Step {i}: {agent_name.title()} - {step['action'].replace('_', ' ').title()}", expanded=(i == len(result["agent_steps"]))):
 col_a, col_b = st.columns([1, 3])

 with col_a:
 st.caption("**Agent:**")
 st.write(agent_name.title())
 st.caption("**Duration:**")
 st.write(f"{step['duration']:.2f}s")

 if step.get("metadata"):
 st.caption("**Metadata:**")
 for key, value in step["metadata"].items():
 st.caption(f"• {key}: {value}")

 with col_b:
 st.caption("**Output:**")
 st.markdown(step["output_data"])

 # Final Output
 st.divider()
 st.subheader(" Final Output")
 st.markdown(result["final_output"])

 # Download button
 col_download, col_clear = st.columns([3, 1])

 with col_download:
 st.download_button(
 label=" Download Result",
 data=result["final_output"],
 file_name=f"result_{int(time.time())}.txt",
 mime="text/plain",
 use_container_width=True
 )

 with col_clear:
 if st.button(" Clear", use_container_width=True):
 st.session_state.current_result = None
 st.rerun()

# Task History
if st.session_state.task_history:
 st.divider()
 st.subheader(" Task History")

 for i, task in enumerate(reversed(st.session_state.task_history[-5:]), 1):
 with st.expander(f"{task['timestamp'].strftime('%H:%M:%S')} - {task['type'].title()}: {task['task'][:50]}..."):
 st.write(f"**Task:** {task['task']}")
 st.write(f"**Agents:** {task['result']['total_agents_used']}")
 st.write(f"**Duration:** {task['result']['total_duration']:.1f}s")

 if st.button(f"View Full Result", key=f"view_{i}"):
 st.session_state.current_result = task['result']
 st.rerun()


# ============================================================================
# FOOTER
# ============================================================================

st.divider()

col1, col2, col3 = st.columns(3)

with col1:
 st.caption(" Multi-Agent Collaboration")

with col2:
 st.caption(" Iterative Refinement")

with col3:
 st.caption(" Quality Tracking")

"""
Streamlit frontend for Customer Support Routing System.
Interactive UI to test and visualize intelligent routing.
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
 page_title="Customer Support Routing",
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


def send_request(message: str, thread_id: str, customer_id: str = None, priority: str = "normal"):
 """Send a support request to the API."""
 try:
 payload = {
 "message": message,
 "thread_id": thread_id,
 "customer_id": customer_id,
 "priority": priority,
 "metadata": {}
 }

 response = requests.post(
 f"{API_URL}/route",
 json=payload,
 timeout=30
 )

 if response.status_code == 200:
 return response.json()
 else:
 return None

 except Exception as e:
 st.error(f"Error: {str(e)}")
 return None


def get_history(thread_id: str):
 """Get conversation history."""
 try:
 response = requests.get(f"{API_URL}/history/{thread_id}", timeout=10)
 if response.status_code == 200:
 return response.json()
 return None
 except:
 return None


def clear_history(thread_id: str):
 """Clear conversation history."""
 try:
 response = requests.delete(f"{API_URL}/history/{thread_id}", timeout=10)
 return response.status_code == 200
 except:
 return False


def get_stats():
 """Get routing statistics."""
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

if "messages" not in st.session_state:
 st.session_state.messages = []

if "thread_id" not in st.session_state:
 st.session_state.thread_id = f"customer_{int(time.time())}"

if "customer_id" not in st.session_state:
 st.session_state.customer_id = None

if "route_history" not in st.session_state:
 st.session_state.route_history = []


# ============================================================================
# SIDEBAR
# ============================================================================

with st.sidebar:
 st.title(" Support Routing")

 # API Status
 st.subheader("API Status")
 if check_api_health():
 st.success(" Connected")
 else:
 st.error(" Cannot connect to backend API")
 st.info("Make sure the backend is running:\n```bash\ncd backend\npython app.py\n```")

 st.divider()

 # Customer Info
 st.subheader("Customer Info")
 customer_id = st.text_input(
 "Customer ID (optional)",
 value=st.session_state.customer_id or "",
 placeholder="cust_12345"
 )
 st.session_state.customer_id = customer_id if customer_id else None

 priority = st.selectbox(
 "Priority",
 ["normal", "high", "urgent", "low"],
 index=0
 )

 st.divider()

 # Thread Management
 st.subheader("Conversation")
 st.text(f"Thread ID: {st.session_state.thread_id[-8:]}")

 col1, col2 = st.columns(2)

 with col1:
 if st.button(" Load History", use_container_width=True):
 history = get_history(st.session_state.thread_id)
 if history:
 st.session_state.messages = history["messages"]
 st.session_state.route_history = history.get("route_history", [])
 st.success("History loaded!")
 st.rerun()

 with col2:
 if st.button(" Clear", use_container_width=True):
 st.session_state.messages = []
 st.session_state.route_history = []
 clear_history(st.session_state.thread_id)
 st.rerun()

 if st.button(" New Conversation", use_container_width=True):
 st.session_state.thread_id = f"customer_{int(time.time())}"
 st.session_state.messages = []
 st.session_state.route_history = []
 st.rerun()

 st.divider()

 # Quick Test Messages
 st.subheader("Quick Test Messages")

 test_messages = {
 " Technical": "My application crashes when I try to export data to CSV format",
 " Billing": "I was charged twice for my monthly subscription",
 " Sales": "What's your pricing for teams with 50+ users?",
 " Unclear": "I need help",
 " Critical": "Data loss! Multiple users affected, production is down!"
 }

 for label, message in test_messages.items():
 if st.button(label, use_container_width=True):
 # Add to chat
 st.session_state.messages.append({"role": "user", "content": message})
 st.rerun()

 st.divider()

 # Statistics
 st.subheader(" Statistics")
 if st.button("Refresh Stats", use_container_width=True):
 stats = get_stats()
 if stats:
 st.metric("Total Requests", stats["total_requests"])
 st.metric("Avg Confidence", f"{stats['average_confidence']:.0%}")
 st.metric("Escalation Rate", f"{stats['escalation_rate']:.0%}")
 st.metric("Clarification Rate", f"{stats['clarification_rate']:.0%}")

 if stats["category_breakdown"]:
 st.write("**Category Breakdown:**")
 for category, count in stats["category_breakdown"].items():
 st.write(f"• {category}: {count}")


# ============================================================================
# MAIN CONTENT
# ============================================================================

st.title("Customer Support Routing System")
st.caption("Day 8: Conditional Routing & Cycles with LangGraph")

# Display route history
if st.session_state.route_history:
 with st.expander(" Route History", expanded=False):
 for i, route in enumerate(st.session_state.route_history, 1):
 node = route.get("node", "unknown")
 timestamp = route.get("timestamp", 0)

 # Format timestamp
 if timestamp:
 dt = datetime.fromtimestamp(timestamp)
 time_str = dt.strftime("%H:%M:%S")
 else:
 time_str = "N/A"

 # Color code by node type
 if "agent" in node:
 emoji = ""
 color = "blue"
 elif node == "classifier":
 emoji = ""
 color = "green"
 elif node == "clarification":
 emoji = ""
 color = "orange"
 elif node == "escalation":
 emoji = ""
 color = "red"
 else:
 emoji = ""
 color = "gray"

 st.markdown(f":{color}[{emoji} **{i}.** {node} at {time_str}]")

 # Show additional info
 if route.get("category"):
 st.caption(f" Category: {route['category']} (confidence: {route.get('confidence', 0):.0%})")

# Chat interface
st.subheader(" Conversation")

# Display chat messages
for message in st.session_state.messages:
 role = message["role"]
 content = message["content"]

 if role == "user":
 with st.chat_message("user"):
 st.markdown(content)
 elif role == "assistant":
 with st.chat_message("assistant"):
 st.markdown(content)

# Chat input
if prompt := st.chat_input("Type your support request..."):
 # Add user message
 st.session_state.messages.append({"role": "user", "content": prompt})

 # Display user message
 with st.chat_message("user"):
 st.markdown(prompt)

 # Get response from API
 with st.chat_message("assistant"):
 with st.spinner("Routing your request..."):
 response_data = send_request(
 prompt,
 st.session_state.thread_id,
 st.session_state.customer_id,
 priority
 )

 if response_data:
 response_text = response_data["response"]

 # Display response
 st.markdown(response_text)

 # Show routing info
 category = response_data.get("category", "unknown")
 confidence = response_data.get("confidence", 0.0)
 route_taken = response_data.get("route_taken", "unknown")
 escalated = response_data.get("escalated", False)
 clarification_needed = response_data.get("clarification_needed", False)

 # Metadata container
 with st.expander("ℹ Routing Info", expanded=False):
 col1, col2, col3 = st.columns(3)

 with col1:
 st.metric("Category", category.title())

 with col2:
 st.metric("Confidence", f"{confidence:.0%}")

 with col3:
 st.metric("Route", route_taken.replace("_", " ").title())

 if escalated:
 st.error(" Request was escalated")

 if clarification_needed:
 st.warning(" Clarification was needed")

 # Add assistant message to chat
 st.session_state.messages.append({
 "role": "assistant",
 "content": response_text
 })

 # Update route history
 if "route_history" in response_data:
 st.session_state.route_history = response_data["route_history"]

 st.rerun()
 else:
 st.error("Failed to get response from API")


# ============================================================================
# FOOTER
# ============================================================================

st.divider()

col1, col2, col3 = st.columns(3)

with col1:
 st.caption(" Intelligent Routing")

with col2:
 st.caption(" Clarification Loops")

with col3:
 st.caption(" Performance Tracking")

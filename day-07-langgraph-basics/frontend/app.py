"""
Streamlit frontend for the LangGraph chatbot.
"""
import streamlit as st
import requests
import json
from datetime import datetime

# Configuration
API_URL = "http://localhost:8000"

# Page configuration
st.set_page_config(
 page_title="LangGraph Chatbot",
 page_icon="",
 layout="wide"
)

# Custom CSS
st.markdown("""
<style>
 .user-message {
 background-color: #e3f2fd;
 padding: 10px;
 border-radius: 10px;
 margin: 5px 0;
 }
 .assistant-message {
 background-color: #f5f5f5;
 padding: 10px;
 border-radius: 10px;
 margin: 5px 0;
 }
 .message-role {
 font-weight: bold;
 margin-bottom: 5px;
 }
</style>
""", unsafe_allow_html=True)


def check_api_health():
 """Check if the API is running."""
 try:
 response = requests.get(f"{API_URL}/health", timeout=2)
 return response.status_code == 200
 except:
 return False


def send_message(message: str, thread_id: str):
 """Send a message to the chatbot API."""
 try:
 response = requests.post(
 f"{API_URL}/chat",
 json={"message": message, "thread_id": thread_id},
 timeout=30
 )
 response.raise_for_status()
 return response.json()
 except requests.exceptions.Timeout:
 st.error("Request timed out. Please try again.")
 return None
 except requests.exceptions.RequestException as e:
 st.error(f"Error communicating with API: {str(e)}")
 return None


def get_history(thread_id: str):
 """Get conversation history from the API."""
 try:
 response = requests.get(f"{API_URL}/history/{thread_id}", timeout=10)
 response.raise_for_status()
 return response.json()
 except:
 return None


def clear_history(thread_id: str):
 """Clear conversation history."""
 try:
 response = requests.delete(f"{API_URL}/history/{thread_id}", timeout=10)
 response.raise_for_status()
 return True
 except:
 return False


# Initialize session state
if "messages" not in st.session_state:
 st.session_state.messages = []

if "thread_id" not in st.session_state:
 st.session_state.thread_id = f"user_{datetime.now().strftime('%Y%m%d_%H%M%S')}"

# Header
st.title(" LangGraph Chatbot")
st.markdown("A stateful chatbot built with LangGraph, FastAPI, and Streamlit")

# Check API health
api_healthy = check_api_health()

if not api_healthy:
 st.error(" Cannot connect to the backend API. Please make sure it's running on http://localhost:8000")
 st.info("To start the backend, run: `cd backend && python app.py`")
 st.stop()

# Sidebar
with st.sidebar:
 st.header("Settings")

 # User info
 user_name = st.text_input("Your Name", value="User", key="user_name")

 # Thread ID
 st.text(f"Thread ID: {st.session_state.thread_id}")

 # Load history button
 if st.button("Load History"):
 history_data = get_history(st.session_state.thread_id)
 if history_data and history_data.get("messages"):
 st.session_state.messages = history_data["messages"]
 st.success(f"Loaded {len(st.session_state.messages)} messages")
 else:
 st.info("No history found for this thread")

 # Clear conversation button
 if st.button("Clear Conversation"):
 if clear_history(st.session_state.thread_id):
 st.session_state.messages = []
 st.success("Conversation cleared!")
 st.rerun()

 # New conversation button
 if st.button("New Conversation"):
 st.session_state.thread_id = f"user_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
 st.session_state.messages = []
 st.success("Started new conversation!")
 st.rerun()

 # Stats
 st.divider()
 st.subheader("Stats")
 st.metric("Messages", len(st.session_state.messages))

 # API Status
 st.divider()
 st.success(" API Connected")

# Main chat interface
st.header("Chat")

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
 # Skip system messages in display

# Chat input
if prompt := st.chat_input("Type your message..."):
 # Add user message to chat
 st.session_state.messages.append({
 "role": "user",
 "content": prompt
 })

 # Display user message
 with st.chat_message("user"):
 st.markdown(prompt)

 # Get bot response
 with st.chat_message("assistant"):
 with st.spinner("Thinking..."):
 response_data = send_message(prompt, st.session_state.thread_id)

 if response_data:
 response_text = response_data["response"]
 st.markdown(response_text)

 # Add assistant response to chat
 st.session_state.messages.append({
 "role": "assistant",
 "content": response_text
 })

 # Update stats in sidebar
 st.rerun()

# Footer
st.divider()
st.markdown("""
<div style='text-align: center; color: gray; font-size: 0.8em;'>
 Built with LangGraph, FastAPI, and Streamlit |
 <a href='http://localhost:8000/docs' target='_blank'>API Docs</a>
</div>
""", unsafe_allow_html=True)

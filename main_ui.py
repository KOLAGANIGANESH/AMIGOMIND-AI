import streamlit as st
from langchain_core.messages import HumanMessage
from graph import app as multi_agent_workflow
from config import config

st.set_page_config(page_title="Multi-Agent OS", layout="wide")

st.title("🚀 Enterprise Multi-Agent AI OS")

# Sidebar for Settings
with st.sidebar:
    st.header("Settings & Providers")
    st.write(f"**Primary Provider:** {config.primary_provider}")
    st.write(f"**Fallback 1:** {config.fallback_provider_1}")
    st.write(f"**Fallback 2:** {config.fallback_provider_2}")
    
    st.divider()
    st.header("File Upload")
    uploaded_file = st.file_uploader("Upload a document (PDF, TXT, CSV)", type=["pdf", "txt", "csv", "docx"])
    if uploaded_file:
        st.success(f"Uploaded {uploaded_file.name}")
        # In a real app, save this to a temp dir and add to state context
        
    st.divider()
    if st.button("Clear Memory"):
        st.session_state.messages = []
        st.rerun()

# Initialize Chat Memory
if "messages" not in st.session_state:
    st.session_state.messages = []

# Display Chat History
for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])

# Chat Input
user_input = st.chat_input("Enter your request (e.g., 'Analyze this code' or 'Research AI trends')")

if user_input:
    # Add user message to UI
    st.session_state.messages.append({"role": "user", "content": user_input})
    with st.chat_message("user"):
        st.markdown(user_input)
        
    # Run Workflow
    with st.chat_message("assistant"):
        with st.status("Thinking...", expanded=True) as status:
            st.write("Initializing Planner...")
            
            # Setup initial state
            initial_state = {
                "messages": [HumanMessage(content=user_input)],
                "task_plan": [],
                "current_task_idx": 0,
                "agent_scratchpad": [],
                "reflection_critique": "",
                "needs_revision": False,
                "final_response": "",
                "context": {}
            }
            
            # Stream execution
            final_state = None
            try:
                for event in multi_agent_workflow.stream(initial_state):
                    for key, value in event.items():
                        st.write(f"✅ **{key.capitalize()} Node Executed**")
                        if key == "planner":
                            plan = value.get("task_plan", [])
                            st.json(plan)
                        elif key == "reflection":
                            if value.get("needs_revision"):
                                st.warning("Reflection required revision.")
                        
                        # Store the latest state to get final_response later
                        final_state = value
                status.update(label="Tasks Completed!", state="complete", expanded=False)
            except Exception as e:
                status.update(label="Error occurred", state="error")
                st.error(f"Execution failed: {str(e)}")
        
        # Display Final Response
        if final_state and "final_response" in final_state:
            response_text = final_state["final_response"]
        elif final_state and final_state.get("agent_scratchpad"):
            # If aggregator wasn't reached, grab last scratchpad
            response_text = final_state["agent_scratchpad"][-1].content
        else:
            response_text = "I'm sorry, I couldn't generate a response."
            
        st.markdown(response_text)
        st.session_state.messages.append({"role": "assistant", "content": response_text})

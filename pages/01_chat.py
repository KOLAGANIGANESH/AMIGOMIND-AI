import streamlit as st
from backend.config import AppSettings
from backend.router import IntelligentRouter
from backend.memory import ConversationMemory

st.header("💬 AI Chat")

settings = AppSettings()
router = IntelligentRouter(settings)
memory = ConversationMemory()

# Model & Persona selection
st.sidebar.subheader("Brain Configuration")
model_choice = st.sidebar.selectbox("Primary Model", ["gemini-2.5-pro", "gemini-2.5-flash", "llama-3.3-70b-versatile", "gpt-4o"])

st.sidebar.subheader("AI Assistant Role")
persona_options = {
    "Helpful Assistant": "You are AmigoMind AI, a helpful, brilliant, and professional AI assistant.",
    "Career Coach": "You are an expert Career Coach. You provide actionable advice on resumes, interviews, and networking.",
    "Expert Programmer": "You are a senior Software Engineer. You write clean, efficient code and explain complex concepts simply.",
    "Ruthless Reviewer": "You are a ruthless, highly critical reviewer. Point out every flaw brutally but constructively."
}
selected_persona = st.sidebar.selectbox("Persona", list(persona_options.keys()))

# Update system prompt if it changed (or just set it on every run for simplicity, but we will clear memory if persona changes)
if st.session_state.get("current_persona") != selected_persona:
    memory.clear()
    memory.add_message("system", persona_options[selected_persona])
    st.session_state["current_persona"] = selected_persona

# Display history
for msg in memory.get_history():
    if msg["role"] == "system":
        continue
    st.chat_message(msg["role"]).write(msg["content"])

user_input = st.chat_input("Ask anything...")

if user_input:
    st.chat_message("user").write(user_input)
    memory.add_message("user", user_input)
    
    with st.chat_message("assistant"):
        with st.spinner(f"{selected_persona} is thinking..."):
            messages = memory.get_history()
            resp = router.completion(messages, stream=False)
            reply = resp.choices[0].message.content
            st.write(reply)
            memory.add_message("assistant", reply)

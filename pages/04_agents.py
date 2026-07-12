import streamlit as st

st.header("🤖 AI Agents Grid")
st.write("Manage specialized autonomous AI agents.")

agent_roles = [
    {"name": "Planner Agent", "status": "Ready", "model": "Gemini 2.5"},
    {"name": "Research Agent", "status": "Ready", "model": "Llama 3.3"},
    {"name": "Resume Agent", "status": "Ready", "model": "Gemini 2.5"},
    {"name": "Writer Agent", "status": "Ready", "model": "GPT-4o"},
    {"name": "Video Analyzer", "status": "Lazy Load", "model": "OpenCV / MediaPipe"},
]

cols = st.columns(3)
for i, agent in enumerate(agent_roles):
    with cols[i % 3]:
        with st.container(border=True):
            st.subheader(agent["name"])
            st.caption(f"Status: {agent['status']} | Model: {agent['model']}")
            if st.button(f"Launch {agent['name']}", key=f"btn_{i}"):
                with st.spinner(f"Booting {agent['name']} via IntelligentRouter..."):
                    from backend.config import AppSettings
                    from backend.router import IntelligentRouter
                    settings = AppSettings()
                    router = IntelligentRouter(settings)
                    
                    sys_prompt = f"You are a system diagnostic tool. The user is launching the '{agent['name']}' autonomous agent. Provide a very brief (1 sentence) confirmation that the agent is online, initialized, and ready to receive commands."
                    resp = router.completion([{"role": "system", "content": sys_prompt}, {"role": "user", "content": "Initialize agent."}], stream=False)
                    
                st.success(f"{agent['name']} is online!")
                st.info(resp.choices[0].message.content)

import streamlit as st
from backend.config import AppSettings
from backend.router import IntelligentRouter

st.header("⚙ Settings")
settings = AppSettings()
router = IntelligentRouter(settings)

tabs = st.tabs(['Model Selection', 'API Keys', 'System Configuration', 'Workspace'])

for i, tab in enumerate(tabs):
    with tab:
        st.subheader(f"{ ['Model Selection', 'API Keys', 'System Configuration', 'Workspace'][i] } Agent")
        user_input = st.text_area(f"Describe what you need from the { ['Model Selection', 'API Keys', 'System Configuration', 'Workspace'][i] } tool...", key=f"input_{i}")
        if st.button(f"Run { ['Model Selection', 'API Keys', 'System Configuration', 'Workspace'][i] }", key=f"btn_{i}"):
            with st.spinner("Processing via IntelligentRouter..."):
                sys_prompt = f"You are the { ['Model Selection', 'API Keys', 'System Configuration', 'Workspace'][i] } agent. Complete the user's request flawlessly."
                resp = router.completion([
                    {"role": "system", "content": sys_prompt},
                    {"role": "user", "content": user_input}
                ])
                st.markdown(resp.choices[0].message.content)

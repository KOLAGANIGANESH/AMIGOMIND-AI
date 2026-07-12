import streamlit as st
from backend.config import AppSettings
from backend.router import IntelligentRouter

st.header("🎤 Interview Prep")
settings = AppSettings()
router = IntelligentRouter(settings)

tabs = st.tabs(['HR Interview', 'Technical', 'System Design', 'Mock Scoring'])

for i, tab in enumerate(tabs):
    with tab:
        st.subheader(f"{ ['HR Interview', 'Technical', 'System Design', 'Mock Scoring'][i] } Agent")
        user_input = st.text_area(f"Describe what you need from the { ['HR Interview', 'Technical', 'System Design', 'Mock Scoring'][i] } tool...", key=f"input_{i}")
        if st.button(f"Run { ['HR Interview', 'Technical', 'System Design', 'Mock Scoring'][i] }", key=f"btn_{i}"):
            with st.spinner("Processing via IntelligentRouter..."):
                sys_prompt = f"You are the { ['HR Interview', 'Technical', 'System Design', 'Mock Scoring'][i] } agent. Complete the user's request flawlessly."
                resp = router.completion([
                    {"role": "system", "content": sys_prompt},
                    {"role": "user", "content": user_input}
                ])
                st.markdown(resp.choices[0].message.content)

import streamlit as st
from backend.config import AppSettings
from backend.router import IntelligentRouter

st.header("⚡ Productivity")
settings = AppSettings()
router = IntelligentRouter(settings)

tabs = st.tabs(['AI Notes', 'Email Writer', 'Calendar Assistant', 'Task Gen'])

for i, tab in enumerate(tabs):
    with tab:
        st.subheader(f"{ ['AI Notes', 'Email Writer', 'Calendar Assistant', 'Task Gen'][i] } Agent")
        user_input = st.text_area(f"Describe what you need from the { ['AI Notes', 'Email Writer', 'Calendar Assistant', 'Task Gen'][i] } tool...", key=f"input_{i}")
        if st.button(f"Run { ['AI Notes', 'Email Writer', 'Calendar Assistant', 'Task Gen'][i] }", key=f"btn_{i}"):
            with st.spinner("Processing via IntelligentRouter..."):
                sys_prompt = f"You are the { ['AI Notes', 'Email Writer', 'Calendar Assistant', 'Task Gen'][i] } agent. Complete the user's request flawlessly."
                resp = router.completion([
                    {"role": "system", "content": sys_prompt},
                    {"role": "user", "content": user_input}
                ])
                st.markdown(resp.choices[0].message.content)

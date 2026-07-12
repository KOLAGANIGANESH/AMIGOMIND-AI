import streamlit as st
from backend.config import AppSettings
from backend.router import IntelligentRouter

st.header("📊 Data Analysis")
settings = AppSettings()
router = IntelligentRouter(settings)

tabs = st.tabs(['CSV Analysis', 'SQL Generator', 'Dashboard Config', 'Business Insights'])

for i, tab in enumerate(tabs):
    with tab:
        st.subheader(f"{ ['CSV Analysis', 'SQL Generator', 'Dashboard Config', 'Business Insights'][i] } Agent")
        user_input = st.text_area(f"Describe what you need from the { ['CSV Analysis', 'SQL Generator', 'Dashboard Config', 'Business Insights'][i] } tool...", key=f"input_{i}")
        if st.button(f"Run { ['CSV Analysis', 'SQL Generator', 'Dashboard Config', 'Business Insights'][i] }", key=f"btn_{i}"):
            with st.spinner("Processing via IntelligentRouter..."):
                sys_prompt = f"You are the { ['CSV Analysis', 'SQL Generator', 'Dashboard Config', 'Business Insights'][i] } agent. Complete the user's request flawlessly."
                resp = router.completion([
                    {"role": "system", "content": sys_prompt},
                    {"role": "user", "content": user_input}
                ])
                st.markdown(resp.choices[0].message.content)

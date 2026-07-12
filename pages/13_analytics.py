import streamlit as st
from backend.config import AppSettings
from backend.router import IntelligentRouter

st.header("📈 Analytics")
settings = AppSettings()
router = IntelligentRouter(settings)

tabs = st.tabs(['Token Usage', 'Model Performance', 'Cost Estimation', 'API Usage'])

for i, tab in enumerate(tabs):
    with tab:
        st.subheader(f"{ ['Token Usage', 'Model Performance', 'Cost Estimation', 'API Usage'][i] } Agent")
        user_input = st.text_area(f"Describe what you need from the { ['Token Usage', 'Model Performance', 'Cost Estimation', 'API Usage'][i] } tool...", key=f"input_{i}")
        if st.button(f"Run { ['Token Usage', 'Model Performance', 'Cost Estimation', 'API Usage'][i] }", key=f"btn_{i}"):
            with st.spinner("Processing via IntelligentRouter..."):
                sys_prompt = f"You are the { ['Token Usage', 'Model Performance', 'Cost Estimation', 'API Usage'][i] } agent. Complete the user's request flawlessly."
                resp = router.completion([
                    {"role": "system", "content": sys_prompt},
                    {"role": "user", "content": user_input}
                ])
                st.markdown(resp.choices[0].message.content)

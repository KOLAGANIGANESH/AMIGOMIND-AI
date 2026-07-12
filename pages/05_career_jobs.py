import streamlit as st
from backend.config import AppSettings
from backend.router import IntelligentRouter

st.header("💼 Career & Jobs")
settings = AppSettings()
router = IntelligentRouter(settings)

tabs = st.tabs(['Resume Analyzer', 'Job Matcher', 'Skill Gap', 'Salary Estimator'])

for i, tab in enumerate(tabs):
    with tab:
        st.subheader(f"{ ['Resume Analyzer', 'Job Matcher', 'Skill Gap', 'Salary Estimator'][i] } Agent")
        user_input = st.text_area(f"Describe what you need from the { ['Resume Analyzer', 'Job Matcher', 'Skill Gap', 'Salary Estimator'][i] } tool...", key=f"input_{i}")
        if st.button(f"Run { ['Resume Analyzer', 'Job Matcher', 'Skill Gap', 'Salary Estimator'][i] }", key=f"btn_{i}"):
            with st.spinner("Processing via IntelligentRouter..."):
                sys_prompt = f"You are the { ['Resume Analyzer', 'Job Matcher', 'Skill Gap', 'Salary Estimator'][i] } agent. Complete the user's request flawlessly."
                resp = router.completion([
                    {"role": "system", "content": sys_prompt},
                    {"role": "user", "content": user_input}
                ])
                st.markdown(resp.choices[0].message.content)

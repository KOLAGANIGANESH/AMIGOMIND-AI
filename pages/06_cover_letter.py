import streamlit as st
from backend.config import AppSettings
from backend.router import IntelligentRouter

st.header("📋 Cover Letters")
settings = AppSettings()
router = IntelligentRouter(settings)

tabs = st.tabs(['Cover Letter Gen', 'HR Email', 'LinkedIn Message', 'Referral'])

for i, tab in enumerate(tabs):
    with tab:
        st.subheader(f"{ ['Cover Letter Gen', 'HR Email', 'LinkedIn Message', 'Referral'][i] } Agent")
        user_input = st.text_area(f"Describe what you need from the { ['Cover Letter Gen', 'HR Email', 'LinkedIn Message', 'Referral'][i] } tool...", key=f"input_{i}")
        if st.button(f"Run { ['Cover Letter Gen', 'HR Email', 'LinkedIn Message', 'Referral'][i] }", key=f"btn_{i}"):
            with st.spinner("Processing via IntelligentRouter..."):
                sys_prompt = f"You are the { ['Cover Letter Gen', 'HR Email', 'LinkedIn Message', 'Referral'][i] } agent. Complete the user's request flawlessly."
                resp = router.completion([
                    {"role": "system", "content": sys_prompt},
                    {"role": "user", "content": user_input}
                ])
                st.markdown(resp.choices[0].message.content)

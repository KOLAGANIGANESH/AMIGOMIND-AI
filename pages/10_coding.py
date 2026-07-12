import streamlit as st
from backend.config import AppSettings
from backend.router import IntelligentRouter

st.header("💻 Coding Assistant")
settings = AppSettings()
router = IntelligentRouter(settings)

tabs = st.tabs(['Code Gen', 'Bug Detection', 'Refactoring', 'Unit Tests'])

for i, tab in enumerate(tabs):
    with tab:
        st.subheader(f"{ ['Code Gen', 'Bug Detection', 'Refactoring', 'Unit Tests'][i] } Agent")
        user_input = st.text_area(f"Describe what you need from the { ['Code Gen', 'Bug Detection', 'Refactoring', 'Unit Tests'][i] } tool...", key=f"input_{i}")
        if st.button(f"Run { ['Code Gen', 'Bug Detection', 'Refactoring', 'Unit Tests'][i] }", key=f"btn_{i}"):
            with st.spinner("Processing via IntelligentRouter..."):
                sys_prompt = f"You are the { ['Code Gen', 'Bug Detection', 'Refactoring', 'Unit Tests'][i] } agent. Complete the user's request flawlessly."
                resp = router.completion([
                    {"role": "system", "content": sys_prompt},
                    {"role": "user", "content": user_input}
                ])
                st.markdown(resp.choices[0].message.content)

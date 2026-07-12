import os
import shutil

# Rename existing ones
if os.path.exists("pages/05_video_voice.py"):
    shutil.move("pages/05_video_voice.py", "pages/08_video_voice.py")
if os.path.exists("pages/06_reports.py"):
    shutil.move("pages/06_reports.py", "pages/11_reports.py")

pages = {
    "05_career_jobs.py": ("💼 Career & Jobs", ["Resume Analyzer", "Job Matcher", "Skill Gap", "Salary Estimator"]),
    "06_cover_letter.py": ("📋 Cover Letters", ["Cover Letter Gen", "HR Email", "LinkedIn Message", "Referral"]),
    "07_interview.py": ("🎤 Interview Prep", ["HR Interview", "Technical", "System Design", "Mock Scoring"]),
    "09_data.py": ("📊 Data Analysis", ["CSV Analysis", "SQL Generator", "Dashboard Config", "Business Insights"]),
    "10_coding.py": ("💻 Coding Assistant", ["Code Gen", "Bug Detection", "Refactoring", "Unit Tests"]),
    "12_productivity.py": ("⚡ Productivity", ["AI Notes", "Email Writer", "Calendar Assistant", "Task Gen"]),
    "13_analytics.py": ("📈 Analytics", ["Token Usage", "Model Performance", "Cost Estimation", "API Usage"]),
    "14_settings.py": ("⚙ Settings", ["Model Selection", "API Keys", "System Configuration", "Workspace"])
}

template = """import streamlit as st
from backend.config import AppSettings
from backend.router import IntelligentRouter

st.header("{title}")
settings = AppSettings()
router = IntelligentRouter(settings)

tabs = st.tabs({tabs_list})

for i, tab in enumerate(tabs):
    with tab:
        st.subheader(f"{{ {tabs_list}[i] }} Agent")
        user_input = st.text_area(f"Describe what you need from the {{ {tabs_list}[i] }} tool...", key=f"input_{{i}}")
        if st.button(f"Run {{ {tabs_list}[i] }}", key=f"btn_{{i}}"):
            with st.spinner("Processing via IntelligentRouter..."):
                sys_prompt = f"You are the {{ {tabs_list}[i] }} agent. Complete the user's request flawlessly."
                resp = router.completion([
                    {{"role": "system", "content": sys_prompt}},
                    {{"role": "user", "content": user_input}}
                ])
                st.markdown(resp.choices[0].message.content)
"""

for fname, (title, tabs_list) in pages.items():
    with open(f"pages/{fname}", "w", encoding="utf-8") as f:
        f.write(template.format(title=title, tabs_list=str(tabs_list)))

print("V3 Pages generated successfully.")

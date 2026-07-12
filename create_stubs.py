import os

os.makedirs('pages', exist_ok=True)
files = [
    ('02_agents.py', '🤖 AI Agents'),
    ('03_documents.py', '📄 Documents'),
    ('04_research.py', '🔍 Research'),
    ('05_career_hub.py', '💼 Career Hub'),
    ('06_resume.py', '📝 Resume Analyzer'),
    ('07_video.py', '🎥 Video Analyzer'),
    ('08_voice.py', '🎙 Voice Assistant'),
    ('09_cover_letter.py', '✉ Cover Letter'),
    ('10_ats_score.py', '📊 ATS Score'),
    ('11_job_search.py', '🔎 Job Search'),
    ('12_reports.py', '📑 Reports')
]
for f, t in files:
    with open(f'pages/{f}', 'w', encoding='utf-8') as out:
        out.write(f'import streamlit as st\nst.title("{t}")\nst.write("Coming in future phases!")\n')

with open('pages/13_legacy.py', 'w', encoding='utf-8') as out:
    out.write('import streamlit as st\nst.title("🛠 Legacy Tools")\nst.write("Old functionality preserved here.")\n')

import streamlit as st

st.set_page_config(
    page_title="AmigoMind AI v2.2",
    page_icon="🚀",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Superfast Inline CSS - New Premium Violet/Gold Theme
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Outfit:wght@400;600;800&display=swap');
    
    html, body, [class*="css"]  {
        font-family: 'Outfit', sans-serif;
    }
    
    /* Removed .stApp background to respect system theme */
    
    /* Logo Area */
    .logo-container {
        display: flex;
        align-items: center;
        gap: 15px;
        padding: 10px 0 30px 0;
    }
    
    .logo-icon {
        font-size: 3rem;
        color: var(--text-color);
    }
    
    .logo-text {
        font-size: 2.2rem;
        font-weight: 800;
        letter-spacing: -1px;
        color: var(--text-color);
    }
    
    /* Buttons */
    .stButton>button {
        border-radius: 8px;
        background: transparent;
        color: var(--text-color) !important;
        font-weight: 600;
        border: 1px solid var(--text-color) !important;
        transition: all 0.3s ease;
    }
    .stButton>button:hover {
        transform: translateY(-2px);
        background: var(--text-color) !important;
        color: var(--background-color) !important;
    }
    
    /* --- Mobile Responsiveness --- */
    @media (max-width: 768px) {
        .logo-text {
            font-size: 1.6rem !important;
        }
        .logo-icon {
            font-size: 2rem !important;
        }
        .stButton>button {
            width: 100% !important;
            padding: 12px !important;
        }
        /* Ensure columns stack properly if forced */
        div[data-testid="column"] {
            width: 100% !important;
            flex: 1 1 100% !important;
            min-width: 100% !important;
        }
        /* Increase padding on mobile to prevent edge-hugging */
        .block-container {
            padding-left: 15px !important;
            padding-right: 15px !important;
        }
    }
</style>
""", unsafe_allow_html=True)

# Application Logo Header
st.markdown("""
<div class="logo-container">
    <div class="logo-icon">🚀</div>
    <div class="logo-text">AmigoMind AI</div>
</div>
""", unsafe_allow_html=True)

# Navigation
pages = {
    "Core Features": [
        st.Page("pages/01_chat.py", title="AI Chat", icon="💬", default=True),
        st.Page("pages/02_tools.py", title="Research AI", icon="🔍"),
        st.Page("pages/03_documents.py", title="Document AI", icon="📄")
    ],
    "Career & Jobs": [
        st.Page("pages/05_career_jobs.py", title="Career Hub", icon="💼"),
        st.Page("pages/06_cover_letter.py", title="Cover Letters", icon="📋"),
        st.Page("pages/07_interview.py", title="Interview Prep", icon="🎤")
    ],
    "Specialized Agents": [
        st.Page("pages/04_agents.py", title="AI Agents Grid", icon="🤖"),
        st.Page("pages/08_video_voice.py", title="Video & Voice", icon="🎙"),
        st.Page("pages/15_voice_studio.py", title="Voice Studio", icon="🎙️"),
        st.Page("pages/09_data.py", title="Data Analysis", icon="📊"),
        st.Page("pages/10_coding.py", title="Coding Assistant", icon="💻")
    ],
    "Enterprise & Settings": [
        st.Page("pages/11_reports.py", title="Reports Generator", icon="📑"),
        st.Page("pages/12_productivity.py", title="Productivity", icon="⚡"),
        st.Page("pages/13_analytics.py", title="Analytics", icon="📈"),
        st.Page("pages/14_settings.py", title="Settings", icon="⚙")
    ]
}

pg = st.navigation(pages)
pg.run()

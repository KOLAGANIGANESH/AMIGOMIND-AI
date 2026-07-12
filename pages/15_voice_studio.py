import streamlit as st
import pandas as pd
import numpy as np
import requests
from backend.config import AppSettings
from backend.router import IntelligentRouter

# Initialize backend services
settings = AppSettings()
router = IntelligentRouter(settings)

def transcribe_audio(audio_bytes: bytes, api_key: str) -> str:
    if not api_key: return "Error: Deepgram API Key not set."
    url = "https://api.deepgram.com/v1/listen?model=nova-2&smart_format=true"
    headers = {
        "Authorization": f"Token {api_key}",
        "Content-Type": "audio/wav"
    }
    response = requests.post(url, headers=headers, data=audio_bytes)
    if response.status_code == 200:
        data = response.json()
        try:
            return data['results']['channels'][0]['alternatives'][0]['transcript']
        except KeyError:
            return "Error parsing transcription."
    return f"Error: Deepgram API failed ({response.status_code})"

def synthesize_speech(text: str, api_key: str) -> bytes:
    if not api_key: return b""
    voice_id = "21m00Tcm4TlvDq8ikWAM" # Default Rachel voice
    url = f"https://api.elevenlabs.io/v1/text-to-speech/{voice_id}"
    headers = {
        "xi-api-key": api_key,
        "Content-Type": "application/json"
    }
    payload = {
        "text": text,
        "model_id": "eleven_monolingual_v1",
        "voice_settings": {"stability": 0.5, "similarity_boost": 0.5}
    }
    response = requests.post(url, headers=headers, json=payload)
    if response.status_code == 200:
        return response.content
    return b""

# Apply custom CSS for styling
st.markdown("""
<style>
    .metric-card {
        background-color: var(--secondary-background-color);
        padding: 20px;
        border-radius: 10px;
        text-align: center;
        border: 1px solid var(--text-color);
        box-shadow: 0 4px 6px rgba(0,0,0,0.1);
    }
    .metric-value {
        font-size: 2.5rem;
        font-weight: bold;
        color: var(--text-color);
    }
    .metric-label {
        font-size: 1rem;
        color: var(--text-color);
        opacity: 0.8;
    }
    
    /* --- Mobile Responsiveness --- */
    @media (max-width: 768px) {
        .metric-value {
            font-size: 1.8rem !important;
        }
        .metric-card {
            padding: 10px !important;
            margin-bottom: 10px !important;
        }
        .metric-label {
            font-size: 0.9rem !important;
        }
    }
</style>
""", unsafe_allow_html=True)

st.title("🎙️ Personal AI Voice Studio")
st.markdown("Create a secure voice profile, interact naturally using speech, receive real-time coaching, and personalize your AI experience.")

# Define Tabs
tabs = st.tabs([
    "📊 Unified Dashboard", 
    "🗣️ Voice Profile (Cloning)", 
    "🔒 Speaker Recognition", 
    "📈 AI Speaking Coach", 
    "🤖 Personalized Assistant"
])

# ==========================================
# Tab 1: Unified Dashboard
# ==========================================
with tabs[0]:
    st.header("Unified Dashboard Overview")
    
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.markdown('<div class="metric-card"><div class="metric-value">Active</div><div class="metric-label">Voice Model Status</div></div>', unsafe_allow_html=True)
    with col2:
        st.markdown('<div class="metric-card"><div class="metric-value">Verified</div><div class="metric-label">Speaker Identity</div></div>', unsafe_allow_html=True)
    with col3:
        st.markdown('<div class="metric-card"><div class="metric-value">88/100</div><div class="metric-label">Comm. Score</div></div>', unsafe_allow_html=True)
    with col4:
        st.markdown('<div class="metric-card"><div class="metric-value">Gemini</div><div class="metric-label">Active AI Model</div></div>', unsafe_allow_html=True)
    
    st.divider()
    st.subheader("Live Conversation Session")
    
    chat_col, stats_col = st.columns([2, 1])
    
    with chat_col:
        st.write("🎙️ **Live Transcript**")
        
        # Initialize session state for chat history
        if "voice_history" not in st.session_state:
            st.session_state.voice_history = []
            
        for msg in st.session_state.voice_history:
            st.chat_message(msg["role"]).write(msg["content"])
            
        audio = st.audio_input("Respond using your voice")
        if audio:
            with st.spinner("Processing with Deepgram..."):
                transcript = transcribe_audio(audio.getvalue(), settings.deepgram_api_key)
                
            if transcript and not transcript.startswith("Error"):
                st.session_state.voice_history.append({"role": "user", "content": transcript})
                st.chat_message("user").write(transcript)
                
                with st.spinner("Generating AI Response (Gemini)..."):
                    messages = [{"role": m["role"], "content": m["content"]} for m in st.session_state.voice_history]
                    messages.insert(0, {"role": "system", "content": "You are a helpful, conversational AI. Keep your responses concise for spoken audio."})
                    
                    ai_resp = router.completion(messages=messages, stream=False)
                    reply_text = ai_resp.choices[0].message.content
                    
                st.session_state.voice_history.append({"role": "assistant", "content": reply_text})
                st.chat_message("assistant").write(reply_text)
                
                with st.spinner("Synthesizing Voice (ElevenLabs)..."):
                    audio_response = synthesize_speech(reply_text, settings.elevenlabs_api_key)
                    if audio_response:
                        st.audio(audio_response, format="audio/mp3", autoplay=True)
            else:
                st.error(transcript)
            
    with stats_col:
        st.write("📊 **Live Analytics**")
        st.progress(90, text="Confidence")
        st.progress(85, text="Fluency")
        st.progress(95, text="Pronunciation")
        
        # Mock waveform
        st.write("〰️ **Voice Energy Waveform**")
        chart_data = pd.DataFrame(np.random.randn(20, 1), columns=["Energy"])
        st.line_chart(chart_data, height=150)


# ==========================================
# Tab 2: Voice Profile (Cloning)
# ==========================================
with tabs[1]:
    st.header("Voice Cloning & Profile Management")
    st.write("Create a high-quality digital voice model from your own voice using authorized AI providers.")
    
    clone_col1, clone_col2 = st.columns(2)
    
    with clone_col1:
        st.subheader("1. Provide Audio Samples")
        upload_mode = st.radio("Choose Input Method", ["Record in App", "Upload Files"])
        
        if upload_mode == "Record in App":
            st.write("Please read the following text clearly:")
            st.info('"The quick brown fox jumps over the lazy dog. I am excited to create my personal AI voice profile today."')
            st.audio_input("Record Voice Sample")
        else:
            st.file_uploader("Upload Audio Files (WAV, MP3)", accept_multiple_files=True)
            
        st.button("Evaluate Audio Quality", type="primary")

    with clone_col2:
        st.subheader("2. Model Configuration")
        provider = st.selectbox("AI Voice Provider", ["ElevenLabs", "PlayAI", "Resemble AI", "Cartesia", "Local Model (Coming Soon)"])
        speaking_style = st.select_slider("Default Speaking Style", options=["Calm", "Professional", "Friendly", "Energetic"])
        
        st.subheader("3. Training Status")
        st.progress(100, text="Training Complete (100%)")
        st.success(f"Voice profile successfully linked via {provider}.")
        
        st.write("Listen to Preview:")
        # Mock audio preview
        st.info("Record a sample and select a provider to generate a preview.")


# ==========================================
# Tab 3: Speaker Recognition
# ==========================================
with tabs[2]:
    st.header("Speaker Recognition & Authentication")
    st.write("Ensure only authorized users can access the personalized assistant and voice cloning capabilities.")
    
    sec_col1, sec_col2 = st.columns(2)
    
    with sec_col1:
        st.subheader("Voice Enrollment Wizard")
        st.write("To enable voice biometric login, we need 3 quick voice samples.")
        
        st.button("Start Enrollment Process")
        
        st.write("Enrollment Progress:")
        st.progress(66, text="Step 2 of 3 Completed")
        
    with sec_col2:
        st.subheader("Security & Multi-User Settings")
        st.toggle("Enable Voice Authentication Login", value=True)
        st.toggle("Automatic Profile Switching", value=True)
        st.toggle("Alert on Unauthorized Speaker Detected", value=False)
        
        st.write("**Registered Profiles:**")
        st.write("👤 Admin Profile (Verified)")
        st.button("+ Add New User Profile")


# ==========================================
# Tab 4: AI Speaking Coach
# ==========================================
with tabs[3]:
    st.header("AI Speaking Coach")
    st.write("Analyze speech in real-time and get actionable communication feedback.")
    
    st.subheader("Performance Metrics")
    m1, m2, m3, m4 = st.columns(4)
    m1.metric("WPM (Speed)", "145", "-5")
    m2.metric("Clarity", "92%", "+2%")
    m3.metric("Filler Words", "3", "-2")
    m4.metric("Pitch Stability", "High", "")

    st.subheader("Detailed Analysis & Suggestions")
    
    analysis_tabs = st.tabs(["Language Analysis", "Coaching Suggestions", "Progress Tracking"])
    
    with analysis_tabs[0]:
        st.markdown("""
        - **Grammar:** Excellent. No structural errors detected.
        - **Vocabulary:** Good variety. Consider using stronger action verbs.
        - **Fillers:** Detected 'um' and 'like' twice. 
        """)
        
    with analysis_tabs[1]:
        st.info("💡 **Suggestion:** Your speaking speed increased towards the end. Try to maintain a steady pace of ~130 WPM.")
        st.info("💡 **Suggestion:** Pitch variation is good, making you sound engaging.")
        
    with analysis_tabs[2]:
        st.write("Communication Score Trend (Last 7 Days)")
        trend_data = pd.DataFrame({
            'Day': ['Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat', 'Sun'],
            'Score': [75, 78, 80, 82, 79, 85, 88]
        }).set_index('Day')
        st.bar_chart(trend_data)


# ==========================================
# Tab 5: Personalized Assistant
# ==========================================
with tabs[4]:
    st.header("Personalized AI Assistant")
    st.write("Configure how your AI understands your work habits, preferences, and communication style.")
    
    st.subheader("Assistant Preferences")
    
    pref_col1, pref_col2 = st.columns(2)
    
    with pref_col1:
        st.text_area("Your Career Goals & Context", "Senior Data Scientist looking to transition into AI Architecture. Focused on Python, GCP, and GenAI.")
        st.multiselect("Favorite Tools/Languages", ["Python", "Streamlit", "Docker", "GCP", "Kubernetes"], default=["Python", "Streamlit"])
        
    with pref_col2:
        st.selectbox("Preferred AI LLM", ["Gemini 3.1 Pro", "Llama 3.3 70B", "Claude 3.5 Sonnet"])
        st.select_slider("Response Technical Depth", options=["Beginner", "Intermediate", "Advanced", "Expert"], value="Advanced")
        st.toggle("Respond in Cloned Voice (Requires Module 1)", value=True)
        
    st.subheader("Memory & Workflows")
    st.write("The AI automatically learns from your voice interactions. You can view or clear saved memories here.")
    st.button("View Extracted Knowledge Base")
    st.button("Clear Assistant Memory", type="primary")


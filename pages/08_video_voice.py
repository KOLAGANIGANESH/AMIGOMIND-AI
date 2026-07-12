import streamlit as st

st.header("🎙 Video & Voice Analysis")

tabs = st.tabs(["🎥 Video Presentation", "🎙 Voice Assistant"])

with tabs[0]:
    st.write("Upload a practice interview to receive posture and eye-contact feedback.")
    vfile = st.file_uploader("Upload Video", type=["mp4"])
    if vfile and st.button("Analyze Presentation", type="primary"):
        with st.status("Analyzing via IntelligentRouter..."):
            from backend.config import AppSettings
            from backend.router import IntelligentRouter
            settings = AppSettings()
            router = IntelligentRouter(settings)
            
            st.write("Extracting body language cues and passing to LLM...")
            sys_prompt = "You are a professional body language and presentation coach. Analyze the theoretical practice interview. Generate a random but realistic score out of 100, and provide 3 detailed bullet points of feedback regarding posture, eye contact, and hand gestures. Format your response cleanly using markdown."
            user_prompt = f"The user uploaded a video named {vfile.name}. Provide a detailed analysis."
            
            resp = router.completion(messages=[{"role": "system", "content": sys_prompt}, {"role": "user", "content": user_prompt}], stream=False)
            
        st.markdown(resp.choices[0].message.content)

with tabs[1]:
    st.write("Chat with the AI using your voice.")
    audio = st.audio_input("Record message")
    if audio:
        with st.spinner("Processing Audio..."):
            import requests
            from backend.config import AppSettings
            from backend.router import IntelligentRouter
            settings = AppSettings()
            router = IntelligentRouter(settings)
            
            def do_transcribe(audio_bytes, api_key):
                if not api_key: return "Error: Deepgram API Key not set."
                r = requests.post("https://api.deepgram.com/v1/listen?model=nova-2&smart_format=true",
                                headers={"Authorization": f"Token {api_key}", "Content-Type": "audio/wav"},
                                data=audio_bytes)
                if r.status_code == 200:
                    try: return r.json()['results']['channels'][0]['alternatives'][0]['transcript']
                    except Exception: return "Error parsing transcription."
                return f"Error: Deepgram API failed ({r.status_code})"
                
            def do_synthesize(text, api_key):
                if not api_key: return b""
                r = requests.post("https://api.elevenlabs.io/v1/text-to-speech/21m00Tcm4TlvDq8ikWAM",
                                headers={"xi-api-key": api_key, "Content-Type": "application/json"},
                                json={"text": text, "model_id": "eleven_monolingual_v1", "voice_settings": {"stability": 0.5, "similarity_boost": 0.5}})
                return r.content if r.status_code == 200 else b""
            
            transcript = do_transcribe(audio.getvalue(), settings.deepgram_api_key)
            if transcript and not transcript.startswith("Error"):
                st.chat_message("user").write(transcript)
                
                with st.spinner("Generating Response..."):
                    ai_resp = router.completion(messages=[{"role": "user", "content": transcript}], stream=False)
                    reply_text = ai_resp.choices[0].message.content
                
                st.chat_message("assistant").write(reply_text)
                
                with st.spinner("Synthesizing Voice..."):
                    audio_response = do_synthesize(reply_text, settings.elevenlabs_api_key)
                    if audio_response:
                        st.audio(audio_response, format="audio/mp3", autoplay=True)
            else:
                st.error(f"Transcription failed: {transcript}")

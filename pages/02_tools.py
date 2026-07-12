import streamlit as st
from backend.config import AppSettings
from backend.legacy import ResumeAnalyzer, JobScraper

st.header("🛠 Career & Research Tools")
settings = AppSettings()

tabs = st.tabs(["Resume Analyzer", "Job Search", "Deep Research"])

with tabs[0]:
    st.subheader("ATS Resume Scan")
    resume_file = st.file_uploader("Upload Resume (.pdf, .txt)", type=["pdf", "txt"])
    target_job = st.text_area("Target Job Description")
    if st.button("Analyze Resume") and resume_file:
        with st.spinner("Extracting and analyzing..."):
            from backend.legacy import DocumentProcessor
            proc = DocumentProcessor()
            resume_text = proc.extract_text(resume_file.read(), resume_file.name)
            analyzer = ResumeAnalyzer(settings)
            st.markdown(analyzer.analyze(resume_text, target_job))

with tabs[1]:
    st.subheader("Live Job Search")
    role = st.text_input("Role", value="AI Engineer")
    loc = st.text_input("Location", value="Remote")
    if st.button("Search Jobs"):
        with st.spinner("Scraping live data..."):
            scraper = JobScraper(settings)
            st.markdown(scraper.search_jobs(role, loc, "", ""))
            
with tabs[2]:
    st.subheader("Deep Research Agent")
    topic = st.text_input("Research Topic")
    if st.button("Start Research") and topic:
        with st.spinner("Gathering intel via SearchAPI & SerpAPI..."):
            import requests
            context = ""
            if settings.searchapi_api_key:
                res = requests.get("https://www.searchapi.io/api/v1/search", params={"engine": "google", "q": topic, "api_key": settings.searchapi_api_key})
                if res.status_code == 200:
                    for r in res.json().get("organic_results", [])[:3]:
                        context += f"- {r.get('snippet')}\n"
            
            if not context:
                st.warning("No API keys found. Using raw LLM knowledge.")
                
            from backend.router import IntelligentRouter
            router = IntelligentRouter(settings)
            sys_prompt = "You are a Research Analyst. Synthesize the provided data."
            resp = router.completion([{"role": "system", "content": sys_prompt}, {"role": "user", "content": f"Topic: {topic}\n\nData:\n{context}"}])
            st.markdown(resp.choices[0].message.content)

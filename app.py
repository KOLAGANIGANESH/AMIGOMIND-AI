from fastapi import FastAPI, UploadFile, File, Form, HTTPException
from pydantic import BaseModel

from backend.config import AppSettings
from backend.router import IntelligentRouter
from backend.memory import ConversationMemory
from backend.legacy import ResumeAnalyzer, JobScraper, EnhancedRAG, DocumentProcessor

# Initialize FastAPI App
app = FastAPI(
    title="AmigoMind AI Backend API",
    description="Enterprise Multi-Agent AI Career Platform Backend",
    version="2.2.0"
)

# Initialize Services
settings = AppSettings()
router = IntelligentRouter(settings)
memory = ConversationMemory(session_id="api_session")
rag = EnhancedRAG()
doc_processor = DocumentProcessor()

# Pydantic Models for Requests
class ChatRequest(BaseModel):
    message: str

class ResearchRequest(BaseModel):
    query: str
    focus: str = "Web Search"

class JobSearchRequest(BaseModel):
    role: str
    location: str
    experience: str = ""
    resume_text: str = ""

@app.get("/")
def read_root():
    return {"status": "AmigoMind AI Backend is Running"}

@app.post("/chat")
def chat_endpoint(request: ChatRequest):
    try:
        memory.add_message("user", request.message)
        messages = memory.get_history()
        
        resp = router.completion(messages=messages, stream=False)
        reply = resp.choices[0].message.content
        memory.add_message("assistant", reply)
        
        return {"response": reply}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/resume/analyze")
async def analyze_resume(file: UploadFile = File(...), job_description: str = Form("")):
    try:
        content = await file.read()
        resume_text = doc_processor.extract_text(content, file.filename)
        
        analyzer = ResumeAnalyzer(settings)
        report = analyzer.analyze(resume_text, job_description)
        return {"report": report}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/jobs/search")
def search_jobs(req: JobSearchRequest):
    try:
        scraper = JobScraper(settings)
        results = scraper.search_jobs(req.role, req.location, req.experience, req.resume_text)
        return {"results": results}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/research")
def research(req: ResearchRequest):
    try:
        context = []
        
        if settings.tavily_api_key:
            from backend.legacy import get_tavily_client
            tclient = get_tavily_client(settings)
            tres = tclient.search(req.query, max_results=3)
            context.append("TAVILY:\n" + "\n".join(r["content"] for r in tres.get("results", [])))
            
        if settings.searchapi_api_key:
            import requests
            params = {"engine": "google", "q": req.query, "api_key": settings.searchapi_api_key}
            resp = requests.get("https://www.searchapi.io/api/v1/search", params=params)
            if resp.status_code == 200:
                data = resp.json()
                results_text = "SEARCHAPI:\n"
                for res in data.get("organic_results", [])[:3]:
                    results_text += f"- {res.get('title')}: {res.get('snippet')}\n"
                context.append(results_text)
                
        if settings.serpapi_api_key:
            import requests
            params = {"engine": "google", "q": req.query, "api_key": settings.serpapi_api_key}
            resp = requests.get("https://serpapi.com/search", params=params)
            if resp.status_code == 200:
                data = resp.json()
                results_text = "SERPAPI:\n"
                for res in data.get("organic_results", [])[:3]:
                    results_text += f"- {res.get('title')}: {res.get('snippet')}\n"
                context.append(results_text)
                
        sys_prompt = f"You are a Research Agent conducting {req.focus}. Synthesize the gathered facts into a comprehensive report."
        prompt = f"Topic: {req.query}\n\nSearch Data:\n" + "\n\n".join(context)
        
        resp = router.completion([
            {"role": "system", "content": sys_prompt},
            {"role": "user", "content": prompt}
        ])
        
        return {"report": resp.choices[0].message.content}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

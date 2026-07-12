import hashlib
import json
import re
import time
from io import BytesIO
from pathlib import Path
from typing import Any, Optional

from .config import AppSettings, CHROMA_DIR, REPORTS_DIR
from .router import IntelligentRouter

def get_tavily_client(settings: AppSettings) -> Optional[Any]:
    if settings.tavily_api_key:
        from tavily import TavilyClient
        return TavilyClient(api_key=settings.tavily_api_key)
    return None

def get_apify_client(settings: AppSettings) -> Optional[Any]:
    if settings.apify_api_token:
        from apify_client import ApifyClient
        return ApifyClient(settings.apify_api_token)
    return None

def get_chroma_client() -> Any:
    import chromadb
    return chromadb.PersistentClient(path=str(CHROMA_DIR))

def get_embedding_model() -> Any:
    from sentence_transformers import SentenceTransformer
    return SentenceTransformer("all-MiniLM-L6-v2")

class DocumentProcessor:
    def extract_text(self, raw: bytes, filename: str) -> str:
        ext = Path(filename).suffix.lower()
        if ext == ".pdf":
            from pypdf import PdfReader
            return "\n\n".join(p.extract_text() for p in PdfReader(BytesIO(raw)).pages if p.extract_text())
        if ext == ".docx":
            from docx import Document as DocxDocument
            return "\n\n".join(p.text for p in DocxDocument(BytesIO(raw)).paragraphs if p.text.strip())
        return raw.decode("utf-8", errors="replace")

    def process_file(self, file_path: Path) -> list[Any]:
        raw = file_path.read_bytes()
        text = self.extract_text(raw, file_path.name)
        from langchain_text_splitters import RecursiveCharacterTextSplitter
        splitter = RecursiveCharacterTextSplitter(chunk_size=1000, chunk_overlap=200)
        return splitter.create_documents(texts=[text], metadatas=[{"source": file_path.name}])

class ReportExporter:
    def save_markdown(self, content: str, title: str) -> Path:
        clean_title = re.sub(r'[^a-zA-Z0-9_\-]', '_', title)[:30]
        filename = f"{clean_title}_{int(time.time())}.md"
        filepath = REPORTS_DIR / filename
        filepath.write_text(content, encoding="utf-8")
        return filepath

class EnhancedRAG:
    def __init__(self) -> None:
        self.chroma = get_chroma_client()
        self.embedder = get_embedding_model()
        self.collection = self.chroma.get_or_create_collection(name="amigomind_v2", metadata={"hnsw:space": "cosine"})

    def add_document(self, file_path: Path) -> int:
        proc = DocumentProcessor()
        docs = proc.process_file(file_path)
        if not docs: return 0
        ids = [hashlib.md5(d.page_content.encode()).hexdigest() for d in docs]
        texts = [d.page_content for d in docs]
        metas = [{k: str(v) for k, v in d.metadata.items()} for d in docs]
        self.collection.upsert(ids=ids, documents=texts, embeddings=self.embedder.encode(texts).tolist(), metadatas=metas)
        return len(docs)

    def search(self, query: str, n: int = 5) -> list[dict[str, Any]]:
        if self.collection.count() == 0: return []
        hits = self.collection.query(query_embeddings=self.embedder.encode([query]).tolist(), n_results=min(n, self.collection.count()), include=["documents", "metadatas"])
        return [{"text": hits["documents"][0][i], "metadata": hits["metadatas"][0][i]} for i in range(len(hits["documents"][0]))]

    def clear(self) -> None:
        self.chroma.delete_collection("amigomind_v2")
        self.collection = self.chroma.get_or_create_collection(name="amigomind_v2", metadata={"hnsw:space": "cosine"})

class ResumeAnalyzer:
    def __init__(self, settings: AppSettings):
        self.router = IntelligentRouter(settings)
    
    def analyze(self, resume_text: str, job_description: str = "") -> str:
        sys_prompt = "You are an expert ATS (Applicant Tracking System) and HR Recruiter. Analyze the following resume."
        if job_description:
            prompt = f"Evaluate this resume against the following Job Description.\n\nJOB DESCRIPTION:\n{job_description}\n\nRESUME:\n{resume_text}\n\nProvide an ATS Score (0-100), Identified Skills, Missing Skills, and Improvement Suggestions in Markdown format."
        else:
            prompt = f"Evaluate this resume.\n\nRESUME:\n{resume_text}\n\nProvide an ATS Score (0-100), Identified Skills, and general Improvement Suggestions in Markdown format."
            
        resp = self.router.completion(messages=[
            {"role": "system", "content": sys_prompt},
            {"role": "user", "content": prompt}
        ], temperature=0.3)
        return resp.choices[0].message.content

class JobScraper:
    def __init__(self, settings: AppSettings):
        self.apify = get_apify_client(settings)
        self.router = IntelligentRouter(settings)
    
    def search_jobs(self, role: str, location: str, experience: str = "", resume_text: str = "") -> str:
        if not self.apify:
            return "Apify API token is missing. Please configure APIFY_API_TOKEN in .env to use Job Scraping."
            
        exp_query = f"{experience} " if experience else ""
        query = f"'{exp_query}{role}' jobs in '{location}' latest hiring site:linkedin.com/jobs OR site:indeed.com"
        
        try:
            runInput = {
                "queries": query,
                "resultsPerPage": 10,
                "maxPagesPerQuery": 1
            }
            run = self.apify.actor("apify/google-search-scraper").call(run_input=runInput)
            
            jobs = []
            for item in self.apify.dataset(run.default_dataset_id).iterate_items():
                for res in item.get("organicResults", []):
                    jobs.append({
                        "title": res.get("title", "Job Listing"),
                        "url": res.get("url", "#"),
                        "description": res.get("description", "No description available.")
                    })
            
            if not jobs:
                return "No relevant job listings were found."
                
            if resume_text:
                sys_prompt = "You are an AI Career Matchmaker. Review the provided job listings against the user's resume. Score each job from 0-100 based on fit, and provide a 1-sentence reason. Format as a clean Markdown list."
                prompt = f"RESUME:\n{resume_text[:2000]}\n\nJOBS:\n"
                for i, j in enumerate(jobs):
                    prompt += f"{i+1}. {j['title']}\nDesc: {j['description']}\nLink: {j['url']}\n\n"
                    
                resp = self.router.completion([
                    {"role": "system", "content": sys_prompt},
                    {"role": "user", "content": prompt}
                ])
                return f"## AI Job Match Results ({exp_query}{role} in {location})\n\n{resp.choices[0].message.content}"
            else:
                results_md = f"## Job Search Results: {exp_query}{role} in {location}\n\n"
                for j in jobs:
                    results_md += f"### [{j['title']}]({j['url']})\n**Snippet**: {j['description']}\n\n"
                return results_md
            
        except Exception as e:
            return f"❌ Search failed: {e}. Please ensure your APIFY_API_TOKEN in the .env file is correct."

class DocumentGeneratorAgent:
    def __init__(self, settings: AppSettings):
        self.router = IntelligentRouter(settings)
        self.model = "groq/llama-3.3-70b-versatile" if settings.groq_api_key else settings.default_model

    def plan_document(self, request: str) -> dict:
        sys_prompt = "You are a senior document planner. Given a user request, create an execution plan for a formal document. Return ONLY valid JSON."
        prompt = f"""Request: {request}
Return JSON strictly in this format:
{{
    "title": "Document Title",
    "type": "e.g. Business Plan",
    "sections": ["Executive Summary", "Market Analysis", "Conclusion"]
}}"""
        resp = self.router.completion([
            {"role": "system", "content": sys_prompt},
            {"role": "user", "content": prompt}
        ], model_id=self.model, temperature=0.1)
        content = resp.choices[0].message.content
        
        try:
            return json.loads(content)
        except json.JSONDecodeError:
            match = re.search(r'\{.*\}', content, re.DOTALL)
            if match:
                try:
                    return json.loads(match.group(0))
                except Exception:
                    pass
            return {
                "title": "Generated Document",
                "type": "General",
                "sections": ["Introduction", "Main Content", "Conclusion"]
            }
            
    def generate_section(self, title: str, doc_type: str, section: str, context: str = "") -> str:
        sys_prompt = f"You are an expert writer drafting a section for a {doc_type} titled '{title}'. Write professionally."
        prompt = f"Draft the section: '{section}'. Make it detailed and comprehensive."
        if context:
            prompt += f"\n\nContext to include:\n{context}"
            
        resp = self.router.completion([
            {"role": "system", "content": sys_prompt},
            {"role": "user", "content": prompt}
        ], model_id=self.model, temperature=0.5)
        return resp.choices[0].message.content

    def compile_docx(self, plan: dict, contents: list[str]) -> Path:
        from docx import Document
        doc = Document()
        doc.add_heading(plan.get("title", "Generated Document"), 0)
        
        for section, content in zip(plan.get("sections", []), contents):
            doc.add_heading(section, level=1)
            doc.add_paragraph(content)
            
        clean_title = re.sub(r'[^a-zA-Z0-9_\-]', '_', plan.get("title", "Document"))[:30]
        filename = f"{clean_title}_{int(time.time())}.docx"
        filepath = REPORTS_DIR / filename
        doc.save(filepath)
        return filepath

class AgentNetwork:
    def __init__(self, settings: AppSettings):
        self.settings = settings
        self.router = IntelligentRouter(settings)

    def run(self, task: str, image_b64: Optional[str] = None) -> Any:
        yield {"step": "research", "msg": "Researcher Agent: Gathering context..."}
        
        searcher = get_tavily_client(self.settings)
        search_context = ""
        if searcher:
            try:
                res = searcher.search(task, max_results=3)
                search_context = "\n\n".join(r["content"] for r in res.get("results", []))
            except Exception:
                pass
        
        rag = EnhancedRAG()
        rag_context = ""
        if rag.collection.count() > 0:
            hits = rag.search(task, n=3)
            rag_context = "\n\n".join(h["text"] for h in hits)

        yield {"step": "analyst", "msg": "Analyst Agent: Synthesizing facts and visual data..."}
        
        content: list[dict[str, Any]] = [{"type": "text", "text": f"Task: {task}\nWeb Context: {search_context}\nRAG Context: {rag_context}"}]
        
        if image_b64:
            content.append({
                "type": "image_url", 
                "image_url": {"url": f"data:image/jpeg;base64,{image_b64}"}
            })
            
        sys_prompt = "You are the Analyst Agent. Review the context and the image (if provided) and summarize key insights for the Writer Agent."
        
        model = "gemini/gemini-2.5-pro" if image_b64 and self.settings.gemini_api_key else self.settings.default_model
        
        analyst_resp = self.router.completion([
            {"role": "system", "content": sys_prompt},
            {"role": "user", "content": content}
        ], model_id=model, temperature=0.3)
        
        analysis = analyst_resp.choices[0].message.content
        
        yield {"step": "writer", "msg": "Writer Agent: Drafting final comprehensive report...", "analysis": analysis}
        
        writer_prompt = "You are the Writer Agent. Draft a final, polished report based on the Analyst's insights."
        writer_resp = self.router.completion([
            {"role": "system", "content": writer_prompt},
            {"role": "user", "content": f"Analyst Insights:\n{analysis}"}
        ], model_id=self.settings.default_model, temperature=0.7)
        
        yield {"step": "done", "report": writer_resp.choices[0].message.content}

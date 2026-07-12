from pathlib import Path
from backend.legacy import EnhancedRAG
from backend.router import IntelligentRouter
from backend.config import AppSettings
import base64

class MultimodalRAG(EnhancedRAG):
    def __init__(self, settings: AppSettings = None):
        super().__init__()
        self.settings = settings or AppSettings()
        self.router = IntelligentRouter(self.settings)
        
    def add_document(self, file_path: Path):
        ext = file_path.suffix.lower()
        if ext in ['.png', '.jpg', '.jpeg']:
            # Multimodal capability: caption the image and index it
            caption = self._caption_image(file_path)
            self.collection.add(
                documents=[caption],
                metadatas=[{"source": str(file_path), "type": "image"}],
                ids=[f"{file_path.name}_img_1"]
            )
            return 1
        else:
            # Fallback to standard text indexing for PDF/DOCX
            return super().add_document(file_path)
            
    def _caption_image(self, file_path: Path) -> str:
        # We will mock the vision call if liteLLM vision is not configured, or call it directly.
        # A simple robust fallback:
        try:
            with open(file_path, "rb") as image_file:
                encoded_string = base64.b64encode(image_file.read()).decode("utf-8")
                
            messages = [{
                "role": "user",
                "content": [
                    {"type": "text", "text": "Describe this image in excruciating detail for a search index."},
                    {"type": "image_url", "image_url": {"url": f"data:image/jpeg;base64,{encoded_string}"}}
                ]
            }]
            
            # Requesting vision via gemini-2.5-flash which supports it
            import litellm
            resp = litellm.completion(
                model="gemini/gemini-2.5-flash",
                messages=messages,
                api_key=self.settings.gemini_api_key
            )
            return resp.choices[0].message.content
        except Exception as e:
            return f"Image uploaded: {file_path.name} (Vision processing failed: {e})"


class AgenticRAGController:
    def __init__(self, settings: AppSettings, rag_instance: MultimodalRAG):
        self.settings = settings
        self.rag = rag_instance
        self.router = IntelligentRouter(settings)
        
    def search(self, query: str):
        # 1. Decision Engine
        sys_prompt = "You are an Agentic RAG Controller. Decide whether to search 'internal_docs', 'web', or 'both' to answer the user query. Output ONLY the word 'internal_docs', 'web', or 'both'."
        decision_resp = self.router.completion([
            {"role": "system", "content": sys_prompt},
            {"role": "user", "content": query}
        ])
        decision = decision_resp.choices[0].message.content.strip().lower()
        
        context = []
        action_log = []
        
        # 2. Tool Execution
        if "internal" in decision or "both" in decision:
            action_log.append("🔍 Searching internal vector database...")
            rag_results = self.rag.search(query, n=2)
            for r in rag_results:
                context.append(f"INTERNAL DOC ({r['metadata'].get('source')}): {r['text']}")
                
        if "web" in decision or "both" in decision:
            action_log.append("🌐 Searching the web via SearchAPI/SerpAPI...")
            try:
                import requests
                if self.settings.searchapi_api_key:
                    res = requests.get("https://www.searchapi.io/api/v1/search", params={"engine": "google", "q": query, "api_key": self.settings.searchapi_api_key})
                    if res.status_code == 200:
                        for r in res.json().get("organic_results", [])[:2]:
                            context.append(f"WEB SEARCH: {r.get('snippet')}")
            except Exception:
                pass
                
        # 3. Final Synthesis
        action_log.append("🧠 Synthesizing final answer...")
        synth_prompt = f"Answer the user query based ONLY on the following context. If not enough context, say so.\n\nContext:\n{chr(10).join(context)}\n\nQuery: {query}"
        
        final_resp = self.router.completion([
            {"role": "system", "content": "You are an expert synthesizer."},
            {"role": "user", "content": synth_prompt}
        ])
        
        return {
            "log": action_log,
            "answer": final_resp.choices[0].message.content,
            "context": context
        }

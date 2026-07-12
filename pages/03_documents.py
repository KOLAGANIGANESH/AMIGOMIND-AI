import streamlit as st
from backend.advanced_rag import MultimodalRAG, AgenticRAGController
from backend.config import UPLOADS_DIR, AppSettings

st.header("📄 Agentic & Multimodal Document AI")
st.write("Upload PDFs or Images (PNG/JPG). The AI will autonomously decide how to research your queries.")

settings = AppSettings()
rag = MultimodalRAG(settings)
agent = AgenticRAGController(settings, rag)

col1, col2 = st.columns([1, 1])

with col1:
    st.subheader("1. Index Documents")
    uploaded_files = st.file_uploader("Select files (PDF, DOCX, TXT, PNG, JPG)", type=["pdf", "docx", "txt", "png", "jpg", "jpeg"], accept_multiple_files=True)
    if st.button("Index Documents", type="primary") and uploaded_files:
        with st.spinner("Processing (Images will be passed to Vision models for captioning)..."):
            total = sum(rag.add_document((UPLOADS_DIR / f.name).write_bytes(f.read()) or UPLOADS_DIR / f.name) for f in uploaded_files)
            st.success(f"Indexed {total} items!")

with col2:
    st.subheader("2. Agentic Search")
    query = st.text_input("Ask a complex question")
    if st.button("Search") and query:
        with st.status("Agentic RAG routing...", expanded=True) as status:
            results = agent.search(query)
            for log in results["log"]:
                st.write(log)
            status.update(label="Complete", state="complete", expanded=False)
            
        st.markdown("### Answer")
        st.markdown(results["answer"])

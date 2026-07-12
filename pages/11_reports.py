import streamlit as st
from backend.legacy import DocumentGeneratorAgent, AppSettings

st.header("📑 Autonomous Document Generator")
st.write("Provide a topic and let the AI autonomously plan, draft, and compile a complete .docx report.")

settings = AppSettings()
agent = DocumentGeneratorAgent(settings)

topic = st.text_area("Report Topic (e.g., 'Market Analysis of Quantum Computing 2026')")

if st.button("Generate Complete Report", type="primary") and topic:
    with st.status("Autonomously generating your report...", expanded=True) as status:
        st.write("🧠 1. Planning document structure...")
        plan = agent.plan_document(topic)
        st.json(plan)
        
        contents = []
        for sec in plan.get("sections", []):
            st.write(f"✍️ 2. Drafting section: **{sec}**...")
            contents.append(agent.generate_section(plan.get("title", "Report"), "Analysis", sec))
            
        st.write("📄 3. Compiling final DOCX...")
        filepath = agent.compile_docx(plan, contents)
        status.update(label="Report Compilation Finished!", state="complete", expanded=False)
        
    st.success("Your report is ready!")
    with open(filepath, "rb") as f:
        st.download_button(
            "Download Document (.docx)", 
            data=f, 
            file_name=filepath.name, 
            mime="application/vnd.openxmlformats-officedocument.wordprocessingml.document"
        )

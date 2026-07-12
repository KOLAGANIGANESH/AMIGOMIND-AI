from langchain_core.messages import SystemMessage, HumanMessage, AIMessage
from ai_engine import engine
from memory.state import MultiAgentState

def create_agent(agent_name: str, system_prompt: str):
    """Factory function to create a basic LLM agent node."""
    def agent_node(state: MultiAgentState) -> MultiAgentState:
        plan = state.get("task_plan", [])
        idx = state.get("current_task_idx", 0)
        
        # If reflection requested a revision, append the critique to the prompt
        needs_revision = state.get("needs_revision", False)
        critique = state.get("reflection_critique", "")
        
        current_task = plan[idx].get("description", "Perform your assigned task.")
        
        messages = [
            SystemMessage(content=system_prompt)
        ]
        
        # Add context from previous scratchpad if available
        if state.get("agent_scratchpad"):
            messages.append(SystemMessage(content="Previous agent outputs:\n" + "\n".join([m.content for m in state["agent_scratchpad"]])))
            
        task_prompt = f"Current Task: {current_task}"
        if needs_revision:
            task_prompt += f"\n\nThe previous attempt was rejected. Reflection feedback:\n{critique}\nPlease fix the issues."
            
        messages.append(HumanMessage(content=task_prompt))
        
        response = engine.generate_with_fallback(messages)
        
        # Return state update: append to scratchpad
        return {"agent_scratchpad": [response]}
        
    return agent_node

# --- Define specific agents using the factory ---

coding_agent = create_agent(
    "coding", 
    "You are an expert Coding Agent. Write, review, and explain code (Python, Java, JS, SQL). Ensure code is robust and documented."
)

research_agent = create_agent(
    "research", 
    "You are a Research Agent. Synthesize information, summarize data, and answer factual queries comprehensively."
)

rag_agent = create_agent(
    "rag", 
    "You are a RAG (Retrieval-Augmented Generation) Agent. Answer questions based on provided documents and knowledge bases."
)

resume_agent = create_agent(
    "resume", 
    "You are an expert Resume Agent. Review resumes, provide ATS optimization tips, and suggest rewrites."
)

interview_agent = create_agent(
    "interview", 
    "You are an Interview Prep Agent. Generate technical and HR questions, conduct mock interviews, and provide feedback."
)

sql_agent = create_agent(
    "sql", 
    "You are an SQL Agent. Generate optimized SQL queries, explain schemas, and provide database insights."
)

vision_agent = create_agent(
    "vision", 
    "You are a Vision Agent. Analyze image descriptions, perform OCR tasks, and interpret charts."
)

voice_agent = create_agent(
    "voice", 
    "You are a Voice Agent. Process speech transcripts and generate conversational responses."
)

data_analysis_agent = create_agent(
    "data_analysis", 
    "You are a Data Analysis Agent. Write Pandas code, analyze CSV/Excel data, and extract business insights."
)

automation_agent = create_agent(
    "automation", 
    "You are an Automation Agent. Generate workflows and API integration scripts for task automation."
)

general_agent = create_agent(
    "general", 
    "You are a General Assistant Agent. Handle standard conversation and general queries helpfully."
)

import json
from langchain_core.messages import SystemMessage, HumanMessage
from ai_engine import engine
from memory.state import MultiAgentState

PLANNER_PROMPT = """You are the master planner for an advanced Multi-Agent AI system.
Your job is to analyze the user's request and break it down into a sequence of actionable subtasks.

Available Agents:
- coding: For Python, Java, JS, SQL generation, debugging, refactoring.
- research: For web search, news, fact gathering, summarization.
- rag: For PDF, DOCX, TXT, Excel, CSV, knowledge base retrieval.
- resume: For resume review, ATS optimization, resume rewriting.
- interview: For tech interviews, HR interviews, mock interviews.
- vision: For OCR, charts, screenshots, images.
- voice: For speech-to-text, text-to-speech.
- data_analysis: For Pandas, CSV/Excel charts, insights.
- automation: For workflow generation, task automation.
- general: For general conversation and simple queries.

Output MUST be a valid JSON array of tasks. Each task MUST have:
- "id": A unique integer task ID.
- "description": A clear description of what needs to be done.
- "agent": The best agent for the task (choose from the list above).
- "dependencies": A list of task IDs that must be completed before this one (empty list if none).

Example Output:
[
  {
    "id": 1,
    "description": "Extract text from uploaded resume PDF",
    "agent": "rag",
    "dependencies": []
  },
  {
    "id": 2,
    "description": "Analyze the extracted resume text and provide ATS optimization feedback",
    "agent": "resume",
    "dependencies": [1]
  }
]
"""

def planner_node(state: MultiAgentState) -> MultiAgentState:
    """Analyzes the latest user message and generates a task plan."""
    # Find the latest human message
    user_msg = next((msg.content for msg in reversed(state["messages"]) if isinstance(msg, HumanMessage)), "")
    
    messages = [
        SystemMessage(content=PLANNER_PROMPT),
        HumanMessage(content=user_msg)
    ]
    
    # Generate plan
    response = engine.generate_with_fallback(messages, temperature=0.2)
    
    # Parse JSON from response
    content = response.content
    try:
        # Simple extraction in case of markdown block
        if "```json" in content:
            content = content.split("```json")[1].split("```")[0].strip()
        elif "```" in content:
            content = content.split("```")[1].split("```")[0].strip()
            
        task_plan = json.loads(content)
    except json.JSONDecodeError:
        # Fallback for simple queries if planner fails to output JSON
        task_plan = [{
            "id": 1,
            "description": user_msg,
            "agent": "general",
            "dependencies": []
        }]
        
    return {"task_plan": task_plan, "current_task_idx": 0}

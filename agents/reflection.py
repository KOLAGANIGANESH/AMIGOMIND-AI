from langchain_core.messages import SystemMessage, HumanMessage
from ai_engine import engine
from memory.state import MultiAgentState

REFLECTION_PROMPT = """You are a Quality Validation Agent (Reflection Agent) in an advanced Multi-Agent AI system.
Your job is to review the output of the previous agent based on the current task description.
Ensure the response is accurate, complete, free of hallucinations, and addresses the task.

Task: {task}
Previous Output: {output}

Evaluate the output. If it is good, reply ONLY with "PASS".
If it is incomplete, hallucinates, or fails to address the task, reply with "FAIL: " followed by detailed constructive feedback on how to improve it.
"""

def reflection_node(state: MultiAgentState) -> MultiAgentState:
    """Evaluates the latest output in the scratchpad."""
    plan = state.get("task_plan", [])
    idx = state.get("current_task_idx", 0)
    
    if not state.get("agent_scratchpad") or idx >= len(plan):
        return {"needs_revision": False, "reflection_critique": ""}
        
    current_task = plan[idx].get("description", "")
    latest_output = state["agent_scratchpad"][-1].content
    
    prompt = REFLECTION_PROMPT.format(task=current_task, output=latest_output)
    
    response = engine.generate_with_fallback([HumanMessage(content=prompt)], temperature=0.1)
    content = response.content.strip()
    
    if content.startswith("FAIL"):
        return {"needs_revision": True, "reflection_critique": content}
    else:
        # Pass, move to next task
        return {"needs_revision": False, "reflection_critique": "", "current_task_idx": idx + 1}

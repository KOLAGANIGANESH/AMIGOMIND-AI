from langchain_core.messages import SystemMessage, HumanMessage
from ai_engine import engine
from memory.state import MultiAgentState

AGGREGATOR_PROMPT = """You are the Aggregator Agent.
You will be provided with the original user request and a sequence of intermediate outputs from various specialized agents.
Your job is to synthesize these intermediate outputs into a single, cohesive, high-quality, and beautifully formatted final response that directly addresses the user's original request.

Use Markdown formatting. Ensure transitions between different parts of the answer are smooth.

Original User Request:
{user_query}

Intermediate Agent Outputs:
{scratchpad}
"""

def aggregator_node(state: MultiAgentState) -> MultiAgentState:
    """Synthesizes all scratchpad outputs into a final response."""
    user_msg = next((msg.content for msg in reversed(state["messages"]) if isinstance(msg, HumanMessage)), "")
    
    scratchpad_content = "\n\n---\n\n".join(
        [f"Agent Output:\n{msg.content}" for msg in state.get("agent_scratchpad", [])]
    )
    
    if not scratchpad_content:
        return {"final_response": "No tasks were executed."}
        
    prompt = AGGREGATOR_PROMPT.format(user_query=user_msg, scratchpad=scratchpad_content)
    
    response = engine.generate_with_fallback([HumanMessage(content=prompt)], temperature=0.5)
    
    return {"final_response": response.content}

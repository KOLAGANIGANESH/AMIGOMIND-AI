from memory.state import MultiAgentState

def route_task(state: MultiAgentState) -> str:
    """
    Router node logic for LangGraph conditional edges.
    Determines which agent to call next based on the current task.
    """
    plan = state.get("task_plan", [])
    idx = state.get("current_task_idx", 0)
    
    if idx >= len(plan):
        # All tasks done, go to aggregator or finish
        return "aggregator"
        
    current_task = plan[idx]
    agent_name = current_task.get("agent", "general")
    
    # Map the agent string to the actual node name in the graph
    valid_agents = [
        "coding", "research", "rag", "resume", "interview",
        "vision", "voice", "data_analysis", "automation", "general"
    ]
    
    if agent_name in valid_agents:
        return agent_name
        
    return "general" # Fallback

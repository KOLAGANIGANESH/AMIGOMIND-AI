from langgraph.graph import StateGraph, END
from memory.state import MultiAgentState

# Import nodes
from agents.planner import planner_node
from agents.router import route_task
from agents.reflection import reflection_node
from agents.aggregator import aggregator_node
from agents.specialized import (
    coding_agent, research_agent, rag_agent, resume_agent, 
    interview_agent, sql_agent, vision_agent, voice_agent, 
    data_analysis_agent, automation_agent, general_agent
)

def create_multi_agent_graph():
    """Builds the LangGraph for the Multi-Agent System."""
    
    # Initialize graph with the state schema
    workflow = StateGraph(MultiAgentState)
    
    # 1. Add Planner Node
    workflow.add_node("planner", planner_node)
    
    # 2. Add Specialized Agent Nodes
    workflow.add_node("coding", coding_agent)
    workflow.add_node("research", research_agent)
    workflow.add_node("rag", rag_agent)
    workflow.add_node("resume", resume_agent)
    workflow.add_node("interview", interview_agent)
    workflow.add_node("sql", sql_agent)
    workflow.add_node("vision", vision_agent)
    workflow.add_node("voice", voice_agent)
    workflow.add_node("data_analysis", data_analysis_agent)
    workflow.add_node("automation", automation_agent)
    workflow.add_node("general", general_agent)
    
    # 3. Add Reflection and Aggregator
    workflow.add_node("reflection", reflection_node)
    workflow.add_node("aggregator", aggregator_node)
    
    # --- Edges ---
    
    # Start -> Planner
    workflow.set_entry_point("planner")
    
    # Planner -> Router conditional edge
    workflow.add_conditional_edges(
        "planner",
        route_task,
        {
            "coding": "coding",
            "research": "research",
            "rag": "rag",
            "resume": "resume",
            "interview": "interview",
            "sql": "sql",
            "vision": "vision",
            "voice": "voice",
            "data_analysis": "data_analysis",
            "automation": "automation",
            "general": "general",
            "aggregator": "aggregator" # If plan is empty
        }
    )
    
    # All specialized agents -> Reflection
    for agent in ["coding", "research", "rag", "resume", "interview", "sql", "vision", "voice", "data_analysis", "automation", "general"]:
        workflow.add_edge(agent, "reflection")
        
    # Reflection -> Router (if needs revision, go back to agent; else next task)
    def reflection_router(state: MultiAgentState):
        if state.get("needs_revision", False):
            # Needs revision, go back to the SAME agent
            idx = state.get("current_task_idx", 0)
            plan = state.get("task_plan", [])
            if idx < len(plan):
                return plan[idx].get("agent", "general")
            return "general"
        else:
            # Re-evaluate route (next task)
            return route_task(state)

    workflow.add_conditional_edges(
        "reflection",
        reflection_router,
        {
            "coding": "coding",
            "research": "research",
            "rag": "rag",
            "resume": "resume",
            "interview": "interview",
            "sql": "sql",
            "vision": "vision",
            "voice": "voice",
            "data_analysis": "data_analysis",
            "automation": "automation",
            "general": "general",
            "aggregator": "aggregator"
        }
    )
    
    # Aggregator -> END
    workflow.add_edge("aggregator", END)
    
    # Compile the graph
    app = workflow.compile()
    return app

# Expose a compiled instance
app = create_multi_agent_graph()

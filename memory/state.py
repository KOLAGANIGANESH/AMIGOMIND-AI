from typing import Annotated, TypedDict, Any
from langchain_core.messages import BaseMessage
from langgraph.graph.message import add_messages

class MultiAgentState(TypedDict):
    """The shared state for the multi-agent system."""
    
    # Complete conversation history and interactions with the system
    messages: Annotated[list[BaseMessage], add_messages]
    
    # Planner output: list of tasks with assigned agents
    task_plan: list[dict[str, Any]]
    
    # Index tracking which task in the task_plan is currently executing
    current_task_idx: int
    
    # Intermediate scratchpad for agents
    agent_scratchpad: list[BaseMessage]
    
    # Feedback from the reflection agent
    reflection_critique: str
    
    # Flag to indicate if the current output needs revision based on reflection
    needs_revision: bool
    
    # The aggregated final response
    final_response: str
    
    # Shared memory context (e.g., extracted data, tool outputs)
    context: dict[str, Any]

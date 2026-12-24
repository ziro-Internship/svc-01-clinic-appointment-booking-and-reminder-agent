
"""The agent's state: everything the graph remembers."""
from typing import Annotated, Any, TypedDict

from langchain_core.messages import BaseMessage
from langgraph.graph.message import add_messages


class AgentState(TypedDict, total=False):
    messages: Annotated[list[BaseMessage], add_messages]

    # Risky action waiting for human approval.
    pending_action: dict[str, Any] | None

    # Exact tool-call ID approved by the human.
    approved_action_id: str | None

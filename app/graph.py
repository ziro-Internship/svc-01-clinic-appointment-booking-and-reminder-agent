
"""Agent graph with safe human approval using LangGraph interrupts."""

from pathlib import Path

from langchain_core.messages import AIMessage, SystemMessage
from langgraph.checkpoint.memory import MemorySaver
from langgraph.graph import END, START, StateGraph
from langgraph.prebuilt import ToolNode
from langgraph.types import interrupt

from app.llm import get_llm
from app.state import AgentState
from app.tools import NEEDS_APPROVAL, TOOLS

SYSTEM_PROMPT = (
    Path(__file__).parent / "prompts" / "system.md"
).read_text(encoding="utf-8")


def build_graph(llm=None, checkpointer=None):
    model = (llm or get_llm()).bind_tools(TOOLS)

    def agent(state: AgentState):
        reply = model.invoke(
            [SystemMessage(content=SYSTEM_PROMPT), *state["messages"]]
        )
        return {"messages": [reply]}

    def after_agent(state: AgentState):
        last = state["messages"][-1]

        if isinstance(last, AIMessage) and last.tool_calls:
            return "approval"

        return END

    def approval(state: AgentState):
        calls = state["messages"][-1].tool_calls

        risky = [
            call for call in calls
            if call["name"] in NEEDS_APPROVAL
        ]

        # No approval is needed for safe tools.
        if not risky:
            return {
                "pending_action": None,
                "approved_action_id": "not_required",
            }

        # Prepare the action requiring approval.
        if len(risky) == 1:
            approval_id = risky[0]["id"]
            pending = risky[0]
        else:
            approval_id = "batch:" + ":".join(
                call["id"] for call in risky
            )
            pending = {
                "name": "multiple_risky_actions",
                "id": approval_id,
                "tool_calls": risky,
            }

        # Pause execution until the API resumes this graph.
        decision = interrupt({
            "pending_action": pending
        })

        if decision is True:
            return {
                "pending_action": None,
                "approved_action_id": approval_id,
            }

        # Rejected: do not execute the tools.
        return {
            "pending_action": None,
            "approved_action_id": None,
        }

    def after_approval(state: AgentState):
        if state.get("approved_action_id"):
            return "tools"

        return END

    graph = StateGraph(AgentState)

    graph.add_node("agent", agent)
    graph.add_node("approval", approval)
    graph.add_node("tools", ToolNode(TOOLS))

    graph.add_edge(START, "agent")

    graph.add_conditional_edges(
        "agent",
        after_agent,
        ["approval", END],
    )

    graph.add_conditional_edges(
        "approval",
        after_approval,
        ["tools", END],
    )

    graph.add_edge("tools", "agent")

    return graph.compile(
        checkpointer=checkpointer or MemorySaver()
    )

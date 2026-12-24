
"""HTTP API for your agent (Day 12). Run: uvicorn app.api:app --reload"""

from dotenv import load_dotenv
from fastapi import FastAPI
from langchain_core.messages import HumanMessage
from pydantic import BaseModel, Field

from app.graph import build_graph

load_dotenv()

app = FastAPI(title="Agent API")
graph = build_graph()


class ChatIn(BaseModel):
    thread_id: str = Field(min_length=1, max_length=100)
    message: str = Field(min_length=1, max_length=4000)


class ApproveIn(BaseModel):
    thread_id: str = Field(min_length=1, max_length=100)
    approve: bool


@app.get("/health")
def health():
    return {"ok": True}


@app.post("/chat")
def chat(body: ChatIn):
    config = {"configurable": {"thread_id": body.thread_id}}

    out = graph.invoke(
        {"messages": [HumanMessage(content=body.message)]},
        config,
    )

    return {
        "reply": out["messages"][-1].content,
        "pending_action": out.get("pending_action"),
    }


@app.post("/approve")
def approve(body: ApproveIn):
    config = {"configurable": {"thread_id": body.thread_id}}

    # Read the action waiting for approval.
    state = graph.get_state(config)
    pending = state.values.get("pending_action")

    if not pending:
        return {
            "reply": "There is no pending action to approve.",
            "pending_action": None,
        }

    # Reject the action without executing it.
    if not body.approve:
        graph.update_state(
            config,
            {
                "pending_action": None,
                "approved_action_id": None,
            },
        )
        return {
            "reply": "Okay, I won't do that.",
            "pending_action": None,
        }

    # Approve the exact pending action.
    graph.update_state(
        config,
        {"approved_action_id": pending["id"]},
        as_node="agent",
    )

    # Resume the graph.
    out = graph.invoke(None, config)

    return {
        "reply": out["messages"][-1].content,
        "pending_action": out.get("pending_action"),
    }

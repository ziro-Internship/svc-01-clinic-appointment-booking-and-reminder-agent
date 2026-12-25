
"""HTTP API for the clinic appointment agent."""

from dotenv import load_dotenv
from fastapi import FastAPI
from langchain_core.messages import HumanMessage
from pydantic import BaseModel, Field
from langgraph.types import Command
from fastapi.staticfiles import StaticFiles

from app.graph import build_graph

load_dotenv()

app = FastAPI(title="Clinic Appointment Agent API")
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

    state = graph.get_state(config)
    interrupts = state.tasks[0].interrupts if state.tasks else []

    pending = interrupts[0].value.get("pending_action") if interrupts else None

    return {
        "reply": out["messages"][-1].content if out.get("messages") else "",
        "pending_action": pending,
    }


@app.post("/approve")
def approve(body: ApproveIn):
    config = {"configurable": {"thread_id": body.thread_id}}

    state = graph.get_state(config)
    interrupts = state.tasks[0].interrupts if state.tasks else []

    if not interrupts:
        return {
            "reply": "There is no pending action to approve.",
            "pending_action": None,
        }

    if not body.approve:
        out = graph.invoke(Command(resume=False), config)
        return {
            "reply": "Okay, the action was cancelled.",
            "pending_action": None,
        }

    out = graph.invoke(Command(resume=True), config)

    return {
    "reply": out["messages"][-1].content if out.get("messages") else "",
    "tool_results": [
        {
            "tool": message.name,
            "result": message.content,
        }
        for message in out.get("messages", [])
        if getattr(message, "type", None) == "tool"
    ],
    "pending_action": None,
}
@app.get("/debug/{thread_id}")
def debug_state(thread_id: str):
    config = {"configurable": {"thread_id": thread_id}}
    state = graph.get_state(config)

    return {
        "thread_id": thread_id,
        "values": state.values,
        "tasks": [
            {
                "name": task.name,
                "interrupts": [
                    item.value for item in task.interrupts
                ],
            }
            for task in state.tasks
        ],
    }
app.mount(
    "/ui",
    StaticFiles(directory="web", html=True),
    name="web",
)

from fastapi.testclient import TestClient

from app import api
from app.graph import build_graph
from app.llm import OfflineLLM

client = TestClient(api.app)


def test_health():
    assert client.get("/health").json() == {"ok": True}


def test_chat_and_approve(monkeypatch):
    # Use OfflineLLM for predictable testing.
    test_graph = build_graph(llm=OfflineLLM())
    monkeypatch.setattr(api, "graph", test_graph)

    r = client.post(
        "/chat",
        json={
            "thread_id": "api1",
            "message": "send Asha: meeting at 5",
        },
    ).json()

    assert r["pending_action"]["name"] == "send_message"

    # Confirm approval is actually waiting.
    debug = api.graph.get_state(
        {"configurable": {"thread_id": "api1"}}
    )
    assert debug.tasks[0].interrupts

    r = client.post(
        "/approve",
        json={
            "thread_id": "api1",
            "approve": True,
        },
    ).json()

    assert "(demo) message to Asha" in r["reply"]
    assert any(
        result["tool"] == "send_message"
        for result in r["tool_results"]
    )

from langchain_core.messages import HumanMessage

from app.graph import build_graph
from app.llm import OfflineLLM


def run(graph, thread, text):
    return graph.invoke({"messages": [HumanMessage(content=text)]}, {"configurable": {"thread_id": thread}})


def test_lookup_runs_end_to_end():
    out = run(build_graph(OfflineLLM()), "t1", "find Hyderabad")
    assert "Here is what I found" in out["messages"][-1].content
    assert not out.get("pending_action")


def test_risky_tool_waits_for_approval():
    graph = build_graph(OfflineLLM())
    out = run(graph, "t2", "send Ravi: your order is ready")
    assert out["pending_action"]["name"] == "send_message"

    config = {"configurable": {"thread_id": "t2"}}
    graph.update_state(
    config,
    {"approved_action_id": out["pending_action"]["id"]},
    as_node="agent",
)
    out = graph.invoke(None, config)
    assert not out.get("pending_action")
    assert "(demo) message to Ravi" in out["messages"][-1].content


def test_plain_question_gets_an_answer():
    out = run(build_graph(OfflineLLM()), "t3", "hello")
    assert out["messages"][-1].content

def test_conversation_memory_persists_within_thread():
    graph = build_graph(OfflineLLM())
    config = {"configurable": {"thread_id": "memory-test"}}

    graph.invoke(
        {"messages": [HumanMessage(content="My name is Ravi.")]},
        config,
    )

    graph.invoke(
        {"messages": [HumanMessage(content="Hello again.")]},
        config,
    )

    state = graph.get_state(config)
    messages = state.values["messages"]

    assert len(messages) >= 4
    assert any("My name is Ravi." in str(m.content) for m in messages)
    assert any("Hello again." in str(m.content) for m in messages)

def test_rejected_risky_action_does_not_execute():
    graph = build_graph(OfflineLLM())
    config = {"configurable": {"thread_id": "rejection-test"}}

    out = run(
        graph,
        "rejection-test",
        "send Ravi: your appointment is ready",
    )

    assert out["pending_action"]["name"] == "send_message"

    # Reject the action.
    graph.update_state(
        config,
        {
            "pending_action": None,
            "approved_action_id": None,
        },
    )

    state = graph.get_state(config)

    # The action must not have executed.
    assert not any(
        getattr(message, "name", None) == "send_message"
        for message in state.values["messages"]
    )

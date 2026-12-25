
from langchain_core.messages import HumanMessage
from langgraph.types import Command

from app.graph import build_graph
from app.llm import OfflineLLM


def run(graph, thread, text):
    return graph.invoke(
        {"messages": [HumanMessage(content=text)]},
        {"configurable": {"thread_id": thread}},
    )


def test_lookup_runs_end_to_end():
    out = run(build_graph(OfflineLLM()), "t1", "find Hyderabad")
    assert "Here is what I found" in out["messages"][-1].content
    assert not out.get("pending_action")


def test_risky_tool_waits_for_approval():
    graph = build_graph(OfflineLLM())
    config = {"configurable": {"thread_id": "t2"}}

    out = run(graph, "t2", "send Ravi: your order is ready")

    state = graph.get_state(config)
    assert state.tasks[0].interrupts
    pending = state.tasks[0].interrupts[0].value["pending_action"]
    assert pending["name"] == "send_message"

    out = graph.invoke(Command(resume=True), config)

    assert "(demo) message to Ravi" in out["messages"][-1].content
    assert not graph.get_state(config).tasks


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

    run(
        graph,
        "rejection-test",
        "send Ravi: your appointment is ready",
    )

    state = graph.get_state(config)
    assert state.tasks[0].interrupts

    out = graph.invoke(Command(resume=False), config)

    state = graph.get_state(config)

    assert not any(
        getattr(message, "name", None) == "send_message"
        for message in state.values["messages"]
    )
    assert not state.tasks

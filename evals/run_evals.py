
"""Day 14: run the scripted conversations and write evals/report.md."""

import sys
from pathlib import Path

import yaml
from langchain_core.messages import AIMessage, HumanMessage

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from app.graph import build_graph  # noqa: E402


def check(case: dict, out: dict) -> list[str]:
    problems = []
    reply = str(out["messages"][-1].content).lower()

    for word in case.get("expect_text", []):
        if word.lower() not in reply:
            problems.append(f"reply is missing '{word}'")

    tools = [
        c["name"]
        for m in out["messages"]
        if isinstance(m, AIMessage)
        for c in m.tool_calls
    ]

    if case.get("expect_tool") and case["expect_tool"] not in tools:
        problems.append(f"tool {case['expect_tool']} was not called")

    interrupts = out.get("__interrupt__", [])

    pending = next(
        (
            item.value.get("pending_action")
            for item in interrupts
            if isinstance(item.value, dict)
        ),
        None,
    )

    if case.get("expect_pending") and (
        not pending or pending.get("name") != case["expect_pending"]
    ):
        problems.append(
            f"expected to wait for approval of {case['expect_pending']}"
        )

    return problems


def main() -> int:
    cases = yaml.safe_load(
        (ROOT / "evals" / "conversations.yaml").read_text(encoding="utf-8")
    )

    graph = build_graph()
    rows = []
    passed = 0

    for case in cases:
        config = {
            "configurable": {"thread_id": f"eval-{case['id']}"}
        }

        out = graph.invoke(
            {"messages": [HumanMessage(content=case["say"])]},
            config,
        )

        problems = check(case, out)
        passed += not problems

        rows.append(
            f"| {case['id']} | "
            f"{'PASS' if not problems else 'FAIL'} | "
            f"{'; '.join(problems)} |"
        )

    rate = round(100 * passed / max(len(cases), 1))

    report = "\n".join([
        "# Eval report\n",
        f"Pass rate: **{rate}%** ({passed}/{len(cases)})\n",
        "| Case | Result | Notes |",
        "|---|---|---|",
        *rows,
        "",
    ])

    (ROOT / "evals" / "report.md").write_text(
        report, encoding="utf-8"
    )

    print(report)

    return 0 if passed == len(cases) else 1


if __name__ == "__main__":
    raise SystemExit(main())

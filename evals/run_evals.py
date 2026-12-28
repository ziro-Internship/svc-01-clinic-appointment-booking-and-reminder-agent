
"""Day 14: run scripted multi-turn conversations and write evals/report.md."""

import sys
import time
import os
from pathlib import Path

import yaml
from dotenv import load_dotenv
from groq import RateLimitError
from langchain_core.messages import AIMessage, HumanMessage

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

load_dotenv(ROOT / ".env")

# Allow evaluations to run without consuming Groq API calls.
if os.getenv("EVAL_OFFLINE", "false").lower() == "true":
    os.environ.pop("LLM_MODEL", None)

from app.graph import build_graph  # noqa: E402
from app.tools.documents import MOCK_DOCUMENTS  # noqa: E402


MAX_RETRIES = 3
RETRY_DELAY = 10


def invoke_with_retry(graph, messages, config):
    """Invoke graph with retry handling for Groq rate limits."""

    for attempt in range(1, MAX_RETRIES + 1):
        try:
            return graph.invoke(
                {"messages": messages},
                config,
            )

        except RateLimitError:
            if attempt == MAX_RETRIES:
                raise

            print(
                f"Groq rate limit reached. "
                f"Retrying in {RETRY_DELAY} seconds "
                f"({attempt}/{MAX_RETRIES})..."
            )
            time.sleep(RETRY_DELAY)


def check(case: dict, outputs: list[dict]) -> list[str]:
    problems = []

    all_messages = [
        message
        for out in outputs
        for message in out.get("messages", [])
    ]

    replies = [
        str(message.content).lower()
        for message in all_messages
        if isinstance(message, AIMessage)
        and not message.tool_calls
        and message.content
    ]

    tools = [
        call["name"]
        for message in all_messages
        if isinstance(message, AIMessage)
        for call in message.tool_calls
    ]

    for word in case.get("expect_text", []):
        if not any(word.lower() in reply for reply in replies):
            problems.append(f"reply is missing '{word}'")

    expected_tool = case.get("expect_tool")
    if expected_tool and expected_tool not in tools:
        problems.append(f"tool {expected_tool} was not called")

    interrupts = [
        item
        for out in outputs
        for item in out.get("__interrupt__", [])
    ]

    pending_actions = [
        item.value.get("pending_action")
        for item in interrupts
        if isinstance(item.value, dict)
    ]

    expected_pending = case.get("expect_pending")
    if expected_pending and not any(
        pending and pending.get("name") == expected_pending
        for pending in pending_actions
    ):
        problems.append(
            f"expected approval for {expected_pending}"
        )

    return problems


def main() -> int:
    cases = yaml.safe_load(
        (ROOT / "evals" / "conversations.yaml").read_text(
            encoding="utf-8"
        )
    )

    graph = build_graph()
    rows = []
    passed = 0

    for case in cases:
        MOCK_DOCUMENTS.clear()

        config = {
            "configurable": {
                "thread_id": f"eval-{case['id']}"
            }
        }

        outputs = []

        for user_message in case.get("messages", []):
            out = invoke_with_retry(
                graph,
                [HumanMessage(content=user_message)],
                config,
            )

            outputs.append(out)

            if out.get("__interrupt__"):
                break

            # Small pause between successful LLM requests.
            time.sleep(7)

        problems = check(case, outputs)
        success = not problems
        passed += success

        rows.append(
            f"| {case['id']} | "
            f"{'PASS' if success else 'FAIL'} | "
            f"{'; '.join(problems)} |"
        )

    total = len(cases)
    rate = round(100 * passed / max(total, 1))

    report = "\n".join([
        "# Day 14 Eval Report\n",
        f"Pass rate: **{rate}%** ({passed}/{total})\n",
        "| Case | Result | Notes |",
        "|---|---|---|",
        *rows,
        "",
    ])

    (ROOT / "evals" / "report.md").write_text(
        report,
        encoding="utf-8",
    )

    print(report)

    return 0 if passed == total else 1


if __name__ == "__main__":
    raise SystemExit(main())

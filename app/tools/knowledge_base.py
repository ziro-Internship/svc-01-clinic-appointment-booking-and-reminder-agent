
"""Simple local document retrieval for clinic policy RAG."""

from pathlib import Path

from langchain_core.tools import tool

KNOWLEDGE_DIR = Path(__file__).resolve().parent.parent / "knowledge"


def retrieve_documents(query: str, top_k: int = 3) -> list[dict]:
    """Retrieve relevant paragraphs from local Markdown documents."""

    if not query.strip():
        return []

    query_words = set(query.lower().split())
    results = []

    for path in KNOWLEDGE_DIR.glob("*.md"):
        content = path.read_text(encoding="utf-8")
        paragraphs = [
            p.strip()
            for p in content.split("\n\n")
            if p.strip() and not p.strip().startswith("#")
        ]

        for paragraph in paragraphs:
            words = set(paragraph.lower().split())
            score = len(query_words & words)

            if score > 0:
                results.append({
                    "source": path.name,
                    "content": paragraph,
                    "score": score,
                })

    return sorted(
        results,
        key=lambda item: item["score"],
        reverse=True,
    )[:top_k]


@tool
def search_clinic_policies(query: str) -> str:
    """Search clinic policy documents for relevant information."""

    results = retrieve_documents(query)

    if not results:
        return "No relevant clinic policy information was found."

    return "\n\n".join(
        f"Source: {item['source']}\n"
        f"Information: {item['content']}"
        for item in results
    )

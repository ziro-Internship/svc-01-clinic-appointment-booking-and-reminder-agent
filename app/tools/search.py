"""Search tools for clinic doctors and services."""

from langchain_core.tools import tool

from app.tools.database import load_table


@tool
def search_doctors(query: str) -> str:
    """Search doctors by name or specialization."""
    doctors = load_table("doctors")

    query = query.strip().lower()
    if not query:
        return "No search query provided."

    matches = doctors[
        doctors.apply(
            lambda row: row.astype(str).str.lower().str.contains(
                query, regex=False
            ).any(),
            axis=1,
        )
    ]

    return matches.head(10).to_json(orient="records", force_ascii=False)


@tool
def search_services(query: str) -> str:
    """Search clinic services by name."""
    services = load_table("services")

    query = query.strip().lower()
    if not query:
        return "No search query provided."

    matches = services[
        services.apply(
            lambda row: row.astype(str).str.lower().str.contains(
                query, regex=False
            ).any(),
            axis=1,
        )
    ]

    return matches.head(10).to_json(orient="records", force_ascii=False)
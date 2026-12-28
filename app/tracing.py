
"""Langfuse tracing configuration."""

import os

from dotenv import load_dotenv
from langfuse import get_client
from langfuse.langchain import CallbackHandler

load_dotenv()


def get_langfuse_handler():
    """Create a Langfuse callback handler when configured."""

    public_key = os.getenv("LANGFUSE_PUBLIC_KEY")
    secret_key = os.getenv("LANGFUSE_SECRET_KEY")

    if not public_key or not secret_key:
        return None

    try:
        get_client()
        return CallbackHandler()
    except Exception:
        return None


def flush_langfuse():
    """Flush pending traces to Langfuse."""

    if not os.getenv("LANGFUSE_PUBLIC_KEY"):
        return

    try:
        get_client().flush()
    except Exception:
        pass

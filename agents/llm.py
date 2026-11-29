import os
from functools import lru_cache

from langchain_openai import ChatOpenAI


@lru_cache(maxsize=1)
def get_llm():
    """The chat model, created on first use so importing the agents doesn't need an API key.

    Set OPENAI_MODEL to use a different model.
    """
    return ChatOpenAI(model=os.getenv("OPENAI_MODEL", "gpt-4o-mini"), temperature=0)

import os

def llm_enabled() -> bool:
    return os.getenv("LLM_PROVIDER", "none").lower() != "none"

def generate_text(prompt: str) -> str:
    raise NotImplementedError("LLM not configured. Implement provider client.")

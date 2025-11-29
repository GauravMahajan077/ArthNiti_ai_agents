# src/llm_adapter.py
import os
from dotenv import load_dotenv

load_dotenv()

OPENROUTER_API_KEY = os.getenv("OPENROUTER_API_KEY")
# Keep adapter tiny — you can plug other clients similarly.

def call_grok_prompt(prompt: str, model: str = "x-ai/grok-4.1-fast:free", max_tokens: int = 300) -> str:
    """
    Minimal OpenRouter/Grok adapter using the openai-compatible approach.
    This function attempts to call OpenRouter (if key provided). If not, returns a placeholder.
    (We intentionally avoid adding extra SDK deps — use basic requests if needed.)
    """
    if not OPENROUTER_API_KEY:
        return "(LLM disabled) " + prompt[:400]

    try:
        # Use the 'openai' compatible client if installed (the user may have it)
        # But to avoid extra heavy deps, attempt a simple requests call.
        import requests
        url = "https://openrouter.ai/v1/chat/completions"
        headers = {
            "Authorization": f"Bearer {OPENROUTER_API_KEY}",
            "Content-Type": "application/json"
        }
        payload = {
            "model": model,
            "messages": [{"role": "user", "content": prompt}],
            "max_tokens": max_tokens
        }
        resp = requests.post(url, json=payload, headers=headers, timeout=10)
        resp.raise_for_status()
        j = resp.json()
        # best-effort parse
        if "choices" in j and len(j["choices"])>0:
            return j["choices"][0].get("message", {}).get("content", "(no content)")
        return str(j)
    except Exception as e:
        return f"(LLM call failed: {e})"

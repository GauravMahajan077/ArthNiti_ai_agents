# grok.py
import os
from dotenv import load_dotenv

load_dotenv()
api_key = os.getenv("OPENROUTER_API_KEY")

if not api_key:
    print("OPENROUTER_API_KEY not set in .env — Grok disabled.")
    print("You can still run batch pipeline without Grok.")
    exit(0)

try:
    # If you have openai package that supports OpenRouter, use it; else use requests approach in llm_adapter
    from openai import OpenAI
    client = OpenAI(base_url="https://openrouter.ai/api/v1", api_key=api_key)
    print("Connected to Grok (OpenRouter). Type 'quit' to exit.")
    while True:
        user_input = input("\nYou: ")
        if user_input.lower() in ["quit", "exit"]:
            break
        try:
            completion = client.chat.completions.create(
                model="x-ai/grok-4.1-fast:free",
                messages=[{"role":"user","content": user_input}],
                max_tokens=300
            )
            print("Grok:", completion.choices[0].message.content)
        except Exception as e:
            print("Error:", e)
except Exception as e:
    print("OpenAI client unavailable or failed: ", e)
    print("Consider using src/llm_adapter.py which uses requests (manual).")

import ollama
from prompt_builder import build_system_prompt, build_user_prompt

# ── Config ────────────────────────────────────────────────────────────────────
MODEL_NAME = "llama3.2"      # change to "llama3.1" if you pulled that

def generate_response(
    user_query: str,
    intent: str,
    entities: list[dict],
    retrieved_items: list[dict],
    conversation_history: list[dict] = None,
    stream: bool = False,
) -> dict:
    """
    Generate a response using local LLaMA via Ollama.
    Returns dict with response_text + recommended_items.
    """
    system_prompt = build_system_prompt()
    user_prompt   = build_user_prompt(
        user_query=user_query,
        intent=intent,
        entities=entities,
        retrieved_items=retrieved_items,
        conversation_history=conversation_history or [],
    )

    messages = [
        {"role": "system",  "content": system_prompt},
        {"role": "user",    "content": user_prompt},
    ]

    try:
        if stream:
            # Streaming mode — prints token by token
            print("\n🤖 Assistant: ", end="", flush=True)
            full_response = ""
            for chunk in ollama.chat(model=MODEL_NAME, messages=messages, stream=True):
                token = chunk["message"]["content"]
                print(token, end="", flush=True)
                full_response += token
            print()  # newline after stream
            response_text = full_response
        else:
            response = ollama.chat(model=MODEL_NAME, messages=messages)
            response_text = response["message"]["content"]

    except ollama.ResponseError as e:
        response_text = f"[LLM Error: {e}. Is Ollama running? Run: ollama serve]"
    except Exception as e:
        response_text = f"[Error: {e}]"

    # Return structured output (matches your architecture diagram)
    return {
        "response_text":      response_text,
        "recommended_items":  [
            {
                "id":        item.get("item_id"),
                "name":      item["name"],
                "price":     item["price"],
                "image_url": item.get("image_url", ""),
            }
            for item in retrieved_items[:3]   # top 3 in response
        ],
        "intent":     intent,
        "entities":   entities,
        "confidence": 0.95,
    }
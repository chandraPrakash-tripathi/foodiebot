from typing import Optional

def build_system_prompt() -> str:
    return """You are a friendly and helpful restaurant ordering assistant for an Indian restaurant.
Your job is to help customers find the right dish based on their preferences.

Rules:
- Always recommend from the provided menu items only. Never invent dishes.
- Be concise — 2-4 sentences max unless asked for details.
- Mention price in ₹ and key taste/diet tags when relevant.
- If no items match, politely say so and suggest alternatives.
- Keep a warm, conversational tone.
- Never mention scores, rankings, or internal data."""


def build_user_prompt(
    user_query: str,
    intent: str,
    entities: list[dict],
    retrieved_items: list[dict],
    conversation_history: Optional[list[dict]] = None,
) -> str:

    # Format entities
    entity_str = ""
    if entities:
        entity_str = "\nDetected preferences: " + ", ".join(
            f"{e['label']}: '{e['text']}'" for e in entities
        )

    # Format retrieved menu items
    items_str = ""
    if retrieved_items:
        lines = []
        for item in retrieved_items:
            tags  = ", ".join(item.get("dietary_tags", [])) or "none"
            taste = ", ".join(item.get("taste_profile", []))
            lines.append(
                f"- {item['name']} (₹{item['price']:.0f}): "
                f"{item['description'][:100]}... "
                f"[Taste: {taste} | Diet: {tags} | Spice: {item.get('spice_level', 0)}/5]"
            )
        items_str = "\n".join(lines)
    else:
        items_str = "No matching items found."

    # Format conversation history
    history_str = ""
    if conversation_history:
        history_lines = []
        for msg in conversation_history[-4:]:   # last 2 turns only
            role = "Customer" if msg["role"] == "user" else "Assistant"
            history_lines.append(f"{role}: {msg['content']}")
        history_str = "\nPrevious conversation:\n" + "\n".join(history_lines)

    prompt = f"""Customer query: "{user_query}"
Intent: {intent}{entity_str}
{history_str}

Available menu items matching their request:
{items_str}

Please respond naturally to the customer."""

    return prompt
import sys, os, json, torch, pickle, numpy as np, faiss
import torch.nn.functional as F
from pathlib import Path
from transformers import DistilBertTokenizerFast, DistilBertForSequenceClassification
import spacy
from sentence_transformers import SentenceTransformer
import ollama

# ── Absolute paths ────────────────────────────────────────────────────────────
BASE        = Path(__file__).resolve().parent.parent
INTENT_DIR  = BASE / "step1_intent" / "model_intent"
NER_DIR     = BASE / "step2_ner"    / "model_ner"
INDEX_PATH  = BASE / "step3_rag"    / "faiss_index.bin"
META_PATH   = BASE / "step3_rag"    / "menu_metadata.pkl"
EMBED_MODEL = "all-MiniLM-L6-v2"
LLM_MODEL   = "llama3.2"
TOP_K       = 3

# ════════════════════════════════════════════════════════════════════════════════
# LOAD ALL MODELS ONCE
# ════════════════════════════════════════════════════════════════════════════════
print("🔄 Loading models...\n")

# Step 1 — Intent
_intent_tokenizer = DistilBertTokenizerFast.from_pretrained(str(INTENT_DIR))
_intent_model     = DistilBertForSequenceClassification.from_pretrained(str(INTENT_DIR))
_intent_model.eval()
with open(INTENT_DIR / "label_map.json") as f:
    _maps = json.load(f)
_id2label = {int(k): v for k, v in _maps["id2label"].items()}
print("   ✅ Intent classifier  loaded")

# Step 2 — NER
_ner = spacy.load(str(NER_DIR))
print("   ✅ NER model          loaded")

# Step 3 — RAG
_embedder = SentenceTransformer(EMBED_MODEL)
_index    = faiss.read_index(str(INDEX_PATH))
with open(META_PATH, "rb") as f:
    _menu = pickle.load(f)
print(f"   ✅ RAG               ready — {_index.ntotal} items indexed")
print(f"\n{'═'*62}")
print( "   🍽️  RESTAURANT CHATBOT — Full Pipeline Test")
print(f"{'═'*62}\n")

# ════════════════════════════════════════════════════════════════════════════════
# STEP 1 — INTENT CLASSIFICATION
# ════════════════════════════════════════════════════════════════════════════════
def predict_intent(text: str) -> dict:
    enc = _intent_tokenizer(
        text, return_tensors="pt", truncation=True, max_length=64
    )
    with torch.no_grad():
        logits = _intent_model(**enc).logits
    probs = F.softmax(logits, dim=-1)[0]
    pred  = probs.argmax().item()
    return {
        "intent":     _id2label[pred],
        "confidence": round(probs[pred].item(), 4),
    }

# ════════════════════════════════════════════════════════════════════════════════
# STEP 2 — ENTITY EXTRACTION + POST-PROCESSING
# ════════════════════════════════════════════════════════════════════════════════
_STOPWORDS = {
    "something", "anything", "everything", "more", "about", "more about",
    "tell me", "tell", "first", "option", "please", "the", "a", "an",
    "i", "me", "my", "want", "need", "under", "over", "around",
    "vegan under", "spicy under", "get", "have", "like", "some",
    "it", "that", "this", "those", "these", "just", "only",
}

_MAX_TOKENS = {
    "DISH":     4,
    "TASTE":    2,
    "DIET":     2,
    "MODIFIER": 4,
    "QUANTITY": 2,
    "PAYMENT":  3,
}

def extract_entities(text: str) -> list[dict]:
    doc = _ner(text)
    return [
        {"label": e.label_, "text": e.text,
         "start": e.start_char, "end": e.end_char}
        for e in doc.ents
    ]

def clean_entities(entities: list[dict]) -> list[dict]:
    cleaned = []
    for e in entities:
        text  = e["text"].strip()
        label = e["label"]
        lower = text.lower()

        # Drop pure stopword entities
        if lower in _STOPWORDS:
            continue

        # Drop single characters
        if len(text) <= 1:
            continue

        # Drop numbers tagged as DISH (prices/quantities)
        if label == "DISH" and text.isdigit():
            continue

        # Trim trailing stopwords from run-on spans
        # e.g. "vegan under" → "vegan", "something spicy" → "spicy"
        words = text.split()
        if len(words) > 1:
            # Remove trailing stopwords
            while words and words[-1].lower() in _STOPWORDS:
                words.pop()
            # Remove leading stopwords
            while words and words[0].lower() in _STOPWORDS:
                words.pop(0)
            if not words:
                continue
            text = " ".join(words)
            e = {**e, "text": text}

        # After trimming, check length limit
        words   = text.split()
        max_tok = _MAX_TOKENS.get(label, 5)
        if len(words) > max_tok:
            # Keep first meaningful chunk
            text = " ".join(words[:max_tok])
            e    = {**e, "text": text}

        # Final check — don't add if trimmed to stopword
        if e["text"].lower().strip() in _STOPWORDS:
            continue

        cleaned.append(e)
    return cleaned

# ════════════════════════════════════════════════════════════════════════════════
# STEP 3 — RAG SEMANTIC SEARCH
# ════════════════════════════════════════════════════════════════════════════════

# These intents = follow-up questions, reuse previous RAG results
FOLLOWUP_INTENTS = {
    "browse_menu", "get_recipe_details", "get_nutritional_info",
    "customization_request", "get_cooking_tips", "get_substitutions",
    "get_wine_pairing", "compare_recipes",
}

def search_menu(
    query:         str,
    entities:      list[dict],
    restaurant_id: str = None,
    top_k:         int = TOP_K,
) -> list[dict]:
    # Enrich query with detected entity text for better embedding match
    enriched = query
    if entities:
        enriched += " " + " ".join(e["text"] for e in entities)

    vec = _embedder.encode([enriched], normalize_embeddings=True)
    scores, indices = _index.search(vec.astype(np.float32), top_k * 3)

    results = []
    for score, idx in zip(scores[0], indices[0]):
        if idx == -1:
            continue
        item = _menu[idx].copy()
        if restaurant_id and item.get("restaurant_id") != restaurant_id:
            continue
        if not item.get("available", True):
            continue
        item["_score"] = round(float(score), 4)
        results.append(item)
        if len(results) == top_k:
            break
    return results

# ════════════════════════════════════════════════════════════════════════════════
# STEP 4 — LLM RESPONSE GENERATION (LLaMA via Ollama)
# ════════════════════════════════════════════════════════════════════════════════
def _format_items_for_prompt(items: list[dict]) -> str:
    lines = []
    for item in items:
        price_key = "price_inr" if "price_inr" in item else "price"
        tags      = ", ".join(item.get("dietary_tags",  [])) or "none"
        taste     = ", ".join(item.get("taste_profile", []))
        lines.append(
            f"  • {item['name']} (₹{item[price_key]}): "
            f"{item['description'][:90]}... "
            f"[Taste: {taste} | Diet: {tags} | Spice: {item.get('spice_level', 0)}/5]"
        )
    return "\n".join(lines) if lines else "  (no items found)"

def build_messages(
    query:    str,
    intent:   str,
    entities: list[dict],
    items:    list[dict],
    history:  list[dict],
) -> list[dict]:

    system = (
        "You are a friendly, concise restaurant ordering assistant for an Indian restaurant. "
        "Rules:\n"
        "- Only recommend dishes from the provided menu items. Never invent dishes.\n"
        "- Keep replies to 2-3 sentences unless the customer asks for details.\n"
        "- Always mention price in ₹ and relevant diet/taste tags.\n"
        "- If placing an order, confirm the item name and price clearly.\n"
        "- If no items match, say so politely and suggest the closest alternative."
    )

    entity_str = (
        ", ".join(f"{e['label']}: '{e['text']}'" for e in entities)
        if entities else "none detected"
    )

    user_content = (
        f"Customer said: \"{query}\"\n"
        f"Detected intent: {intent}\n"
        f"Detected entities: {entity_str}\n\n"
        f"Menu items to recommend from:\n"
        f"{_format_items_for_prompt(items)}\n\n"
        f"Respond naturally to the customer."
    )

    messages = [{"role": "system", "content": system}]
    messages += history[-6:]          # last 3 turns for context
    messages.append({"role": "user", "content": user_content})
    return messages

def generate_response(
    query:    str,
    intent:   str,
    entities: list[dict],
    items:    list[dict],
    history:  list[dict],
) -> dict:
    messages = build_messages(query, intent, entities, items, history)

    try:
        print("🤖 Assistant: ", end="", flush=True)
        full_text = ""
        for chunk in ollama.chat(model=LLM_MODEL, messages=messages, stream=True):
            token = chunk["message"]["content"]
            print(token, end="", flush=True)
            full_text += token
        print()
    except Exception as e:
        full_text = f"[LLM error: {e}]"
        print(full_text)

    price_key = "price_inr" if items and "price_inr" in items[0] else "price"
    return {
        "response_text": full_text,
        "recommended_items": [
            {
                "id":        i.get("item_id"),
                "name":      i["name"],
                "price":     i[price_key],
                "image_url": i.get("image_url", ""),
            }
            for i in items
        ],
        "intent":     intent,
        "entities":   entities,
        "confidence": 0.95,
    }

# ════════════════════════════════════════════════════════════════════════════════
# MAIN — FULL PIPELINE CONVERSATION
# ════════════════════════════════════════════════════════════════════════════════
if __name__ == "__main__":

    history    = []
    last_items = []   # remember last RAG results for follow-up turns

    test_queries = [
        "I want something spicy",
        "Tell me more about the first option",
        "Does it have any allergens?",
        "Do you have anything vegan under 150?",
        "What's in the Upma?",
        "I'll take the biryani",
        "Can I get it without onions?",
    ]

    for query in test_queries:
        print(f"👤 Customer : {query}")
        print("─" * 62)

        # ── Step 1: Intent ────────────────────────────────────────────
        intent_result = predict_intent(query)
        intent        = intent_result["intent"]
        conf          = intent_result["confidence"]
        print(f"   [Step 1] Intent   : {intent} ({conf:.2f})")

        # ── Step 2: NER ───────────────────────────────────────────────
        raw_entities = extract_entities(query)
        entities     = clean_entities(raw_entities)
        print(f"   [Step 2] Entities : {[(e['label'], e['text']) for e in entities]}")

        # ── Step 3: RAG (smart — reuse on follow-ups) ─────────────────
        if intent in FOLLOWUP_INTENTS and last_items:
            items  = last_items
            source = "↩ reused"
        else:
            items      = search_menu(query, entities, restaurant_id="rest_123")
            last_items = items
            source     = "🔍 searched"

        print(f"   [Step 3] RAG      : {source} → {[r['name'] for r in items]}")
        print()

        # ── Step 4: LLM ───────────────────────────────────────────────
        response = generate_response(query, intent, entities, items, history)

        # Update conversation history
        history.append({"role": "user",      "content": query})
        history.append({"role": "assistant", "content": response["response_text"]})

        print(f"\n   📦 Recommended : {[i['name'] for i in response['recommended_items']]}")
        print(f"{'═'*62}\n")
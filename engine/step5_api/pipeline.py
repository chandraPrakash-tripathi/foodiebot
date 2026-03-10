import sys, json, torch, pickle, numpy as np, faiss
import torch.nn.functional as F
from pathlib import Path
from transformers import DistilBertTokenizerFast, DistilBertForSequenceClassification
import spacy
from sentence_transformers import SentenceTransformer
import ollama

# ── Paths ─────────────────────────────────────────────────────────────────────
BASE        = Path(__file__).resolve().parent.parent
INTENT_DIR  = BASE / "step1_intent" / "model_intent"
NER_DIR     = BASE / "step2_ner"    / "model_ner"
INDEX_PATH  = BASE / "step3_rag"    / "faiss_index.bin"
META_PATH   = BASE / "step3_rag"    / "menu_metadata.pkl"
EMBED_MODEL = "all-MiniLM-L6-v2"
LLM_MODEL   = "llama3.2"
TOP_K       = 3

# ── Follow-up intents → reuse last RAG results ────────────────────────────────
FOLLOWUP_INTENTS = {
    "browse_menu", "get_recipe_details", "get_nutritional_info",
    "customization_request", "get_cooking_tips", "get_substitutions",
    "get_wine_pairing", "compare_recipes",
}

# ── NER cleanup ───────────────────────────────────────────────────────────────
_STOPWORDS = {
    "something", "anything", "everything", "more", "about", "more about",
    "tell me", "tell", "first", "option", "please", "the", "a", "an",
    "i", "me", "my", "want", "need", "under", "over", "around",
    "vegan under", "spicy under", "get", "have", "like", "some",
    "it", "that", "this", "those", "these", "just", "only",
}
_MAX_TOKENS = {
    "DISH": 4, "TASTE": 2, "DIET": 2,
    "MODIFIER": 4, "QUANTITY": 2, "PAYMENT": 3,
}

# ════════════════════════════════════════════════════════════════════════════════
# STARTUP — load all models once
# ════════════════════════════════════════════════════════════════════════════════
print("🔄 Loading pipeline models...")

_intent_tokenizer = DistilBertTokenizerFast.from_pretrained(str(INTENT_DIR))
_intent_model     = DistilBertForSequenceClassification.from_pretrained(str(INTENT_DIR))
_intent_model.eval()
with open(INTENT_DIR / "label_map.json") as f:
    _id2label = {int(k): v for k, v in json.load(f)["id2label"].items()}
print("   ✅ Intent classifier")

_ner = spacy.load(str(NER_DIR))
print("   ✅ NER model")

_embedder = SentenceTransformer(EMBED_MODEL)
_index    = faiss.read_index(str(INDEX_PATH))
with open(META_PATH, "rb") as f:
    _menu = pickle.load(f)
print(f"   ✅ RAG ({_index.ntotal} items)")
print("   ✅ Pipeline ready\n")

# ════════════════════════════════════════════════════════════════════════════════
# STEP 1 — INTENT
# ════════════════════════════════════════════════════════════════════════════════
def predict_intent(text: str) -> dict:
    enc = _intent_tokenizer(text, return_tensors="pt",
                             truncation=True, max_length=64)
    with torch.no_grad():
        logits = _intent_model(**enc).logits
    probs = F.softmax(logits, dim=-1)[0]
    pred  = probs.argmax().item()
    return {"intent": _id2label[pred],
            "confidence": round(probs[pred].item(), 4)}

# ════════════════════════════════════════════════════════════════════════════════
# STEP 2 — NER
# ════════════════════════════════════════════════════════════════════════════════
def extract_entities(text: str) -> list[dict]:
    return [{"label": e.label_, "text": e.text,
              "start": e.start_char, "end": e.end_char}
            for e in _ner(text).ents]

def clean_entities(entities: list[dict]) -> list[dict]:
    cleaned = []
    for e in entities:
        text, label = e["text"].strip(), e["label"]
        if text.lower() in _STOPWORDS or len(text) <= 1:
            continue
        if label == "DISH" and text.isdigit():
            continue
        words = text.split()
        if len(words) > 1:
            while words and words[-1].lower() in _STOPWORDS:
                words.pop()
            while words and words[0].lower() in _STOPWORDS:
                words.pop(0)
            if not words:
                continue
            text = " ".join(words)
            e    = {**e, "text": text}
        words = text.split()
        if len(words) > _MAX_TOKENS.get(label, 5):
            text = " ".join(words[:_MAX_TOKENS[label]])
            e    = {**e, "text": text}
        if e["text"].lower().strip() not in _STOPWORDS:
            cleaned.append(e)
    return cleaned

# ════════════════════════════════════════════════════════════════════════════════
# STEP 3 — RAG
# ════════════════════════════════════════════════════════════════════════════════
def search_menu(query: str, entities: list[dict],
                restaurant_id: str = None, top_k: int = TOP_K) -> list[dict]:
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
# STEP 4 — LLM
# ════════════════════════════════════════════════════════════════════════════════
def _format_items(items: list[dict]) -> str:
    lines = []
    for item in items:
        price_key = "price_inr" if "price_inr" in item else "price"
        lines.append(
            f"  • {item['name']} (₹{item[price_key]}): "
            f"{item['description'][:90]}... "
            f"[Taste: {', '.join(item.get('taste_profile', []))} | "
            f"Diet: {', '.join(item.get('dietary_tags', [])) or 'none'} | "
            f"Spice: {item.get('spice_level', 0)}/5 | "
            f"Allergens: {', '.join(item.get('allergens', [])) or 'none'}]"
        )
    return "\n".join(lines) if lines else "  (no matching items)"

def generate_response(query: str, intent: str, entities: list[dict],
                      items: list[dict], history: list[dict]) -> str:
    system = (
        "You are a friendly restaurant ordering assistant for an Indian restaurant. "
        "Rules:\n"
        "- Only recommend dishes from the provided menu. Never invent dishes.\n"
        "- Be concise (2-3 sentences) unless asked for details.\n"
        "- Always mention price in ₹ and relevant diet/taste tags.\n"
        "- If placing an order, confirm item name and price clearly.\n"
        "- If no items match, say so politely."
    )
    entity_str = (", ".join(f"{e['label']}: '{e['text']}'" for e in entities)
                  if entities else "none")
    user_content = (
        f"Customer: \"{query}\"\n"
        f"Intent: {intent} | Entities: {entity_str}\n\n"
        f"Available menu items:\n{_format_items(items)}\n\n"
        f"Respond naturally to the customer."
    )
    messages = ([{"role": "system", "content": system}]
                + history[-6:]
                + [{"role": "user", "content": user_content}])
    try:
        resp = ollama.chat(model=LLM_MODEL, messages=messages, stream=False)
        return resp["message"]["content"]
    except Exception as e:
        return f"Sorry, I'm having trouble responding right now. ({e})"

# ════════════════════════════════════════════════════════════════════════════════
# MAIN PIPELINE FUNCTION — called by FastAPI
# ════════════════════════════════════════════════════════════════════════════════
def run_pipeline(
    message:       str,
    restaurant_id: str,
    history:       list[dict],
    last_items:    list[dict],
) -> dict:
    # Step 1
    intent_result = predict_intent(message)
    intent        = intent_result["intent"]
    confidence    = intent_result["confidence"]

    # Step 2
    entities = clean_entities(extract_entities(message))

    # Step 3 — reuse on follow-up intents
    if intent in FOLLOWUP_INTENTS and last_items:
        items      = last_items
        rag_source = "reused"
    else:
        items      = search_menu(message, entities, restaurant_id)
        rag_source = "searched"

    # Step 4
    response_text = generate_response(message, intent, entities, items, history)

    price_key = "price_inr" if items and "price_inr" in items[0] else "price"
    return {
        "response_text": response_text,
        "recommended_items": [
            {"id":        i.get("item_id"),
             "name":      i["name"],
             "price":     i[price_key],
             "image_url": i.get("image_url", "")}
            for i in items
        ],
        "intent":     intent,
        "entities":   entities,
        "confidence": confidence,
        "new_items":  items,          # passed back to session store
        "_rag":       rag_source,     # debug info
    }
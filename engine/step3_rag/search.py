import json
import pickle
import numpy as np
import faiss
from sentence_transformers import SentenceTransformer

# ── Config ────────────────────────────────────────────────────────────────────
INDEX_PATH  = "./faiss_index.bin"
META_PATH   = "./menu_metadata.pkl"
EMBED_MODEL = "all-MiniLM-L6-v2"
TOP_K       = 5

# ── Load once (in production, load at startup) ────────────────────────────────
print("🔄 Loading RAG components...")
embedder = SentenceTransformer(EMBED_MODEL)
index    = faiss.read_index(INDEX_PATH)

with open(META_PATH, "rb") as f:
    menu = pickle.load(f)

print(f"✅ Ready | {index.ntotal} menu items indexed\n")

# ── Core search function ───────────────────────────────────────────────────────
def search_menu(
    query: str,
    intent: str        = None,
    entities: list     = None,
    restaurant_id: str = None,
    top_k: int         = TOP_K,
) -> list[dict]:
    """
    Semantic search over menu items.
    Enriches the query with intent + entity context for better retrieval.
    """
    # Build enriched query from NER entities
    enriched = query
    if entities:
        entity_texts = [e["text"] for e in entities]
        enriched = query + " " + " ".join(entity_texts)

    # Embed & search
    vec = embedder.encode([enriched], normalize_embeddings=True)
    scores, indices = index.search(vec.astype(np.float32), top_k * 3)  # over-fetch for filtering

    results = []
    for score, idx in zip(scores[0], indices[0]):
        if idx == -1:
            continue
        item = menu[idx].copy()

        # Filter by restaurant if provided
        if restaurant_id and item.get("restaurant_id") != restaurant_id:
            continue

        # Filter unavailable items
        if not item.get("available", True):
            continue

        item["_score"] = round(float(score), 4)
        results.append(item)

        if len(results) == top_k:
            break

    return results


def format_results(results: list[dict]) -> str:
    """Pretty print for debugging."""
    lines = []
    for i, item in enumerate(results, 1):
        tags  = ", ".join(item.get("dietary_tags", [])) or "none"
        taste = ", ".join(item.get("taste_profile", []))
        lines.append(
            f"{i}. {item['name']} (₹{item['price_inr']}) "
            f"[score: {item['_score']:.3f}]\n"
            f"   {item['description'][:80]}...\n"
            f"   Taste: {taste} | Diet: {tags} | Spice: {item.get('spice_level', 0)}/5"
        )
    return "\n".join(lines)


# ── Test queries ──────────────────────────────────────────────────────────────
if __name__ == "__main__":
    test_cases = [
        {
            "query": "I want something spicy",
            "intent": "search_by_taste",
            "entities": [{"label": "TASTE", "text": "spicy"}],
        },
        {
            "query": "jain food please",
            "intent": "search_by_diet",
            "entities": [{"label": "DIET", "text": "jain"}],
        },
        {
            "query": "something under 100 rupees",
            "intent": "price_inquiry",
            "entities": [],
        },
        {
            "query": "something creamy for dinner",
            "intent": "search_by_taste",
            "entities": [{"label": "TASTE", "text": "creamy"}],
        },
        {
            "query": "gluten free dessert",
            "intent": "dietary_restriction",
            "entities": [{"label": "DIET", "text": "gluten free"}, {"label": "DISH", "text": "dessert"}],
        },
        {
            "query": "veg biryani",
            "intent": "order_food",
            "entities": [{"label": "DIET", "text": "veg"}, {"label": "DISH", "text": "biryani"}],
        },
        {
            "query": "something light for breakfast",
            "intent": "search_by_category",
            "entities": [],
        },
    ]

    print("🔍 RAG Search Results\n" + "═" * 60)
    for tc in test_cases:
        print(f"\n📌 Query   : \"{tc['query']}\"")
        print(f"   Intent  : {tc['intent']}")
        print(f"   Entities: {tc['entities']}")
        print(f"\n   Top {TOP_K} Results:")
        results = search_menu(
            query=tc["query"],
            intent=tc["intent"],
            entities=tc["entities"],
            restaurant_id="rest_123",
        )
        if results:
            print(format_results(results))
        else:
            print("   (no results found)")
        print("\n" + "─" * 60)
import json
import numpy as np
import faiss
import pickle
from sentence_transformers import SentenceTransformer

# ── Config ────────────────────────────────────────────────────────────────────
DATA_PATH   = "../dataset/menu_items.json"
INDEX_OUT   = "./faiss_index.bin"
META_OUT    = "./menu_metadata.pkl"
EMBED_MODEL = "all-MiniLM-L6-v2"     # fast, 384-dim, no API needed

# ── Load menu ─────────────────────────────────────────────────────────────────
with open(DATA_PATH, "r", encoding="utf-8") as f:
    menu = json.load(f)

print(f"📋 Loaded {len(menu)} menu items")

# ── Build rich text representation for each item ──────────────────────────────
# The richer the text, the better semantic search works
def item_to_text(item: dict) -> str:
    parts = [
        item["name"],
        item.get("description", ""),
        f"Category: {item.get('category', '')}",
        f"Cuisine: {item.get('cuisine', '')}",
        f"Taste: {', '.join(item.get('taste_profile', []))}",
        f"Diet: {', '.join(item.get('dietary_tags', []))}",
        f"Ingredients: {', '.join(item.get('ingredients', []))}",
        f"Spice level: {item.get('spice_level', 0)}/5",
        f"Allergens: {', '.join(item.get('allergens', []))}",
    ]
    return " | ".join(p for p in parts if p.strip(" |"))

texts = [item_to_text(item) for item in menu]

print(f"\n📝 Sample text representation:")
print(f"   {texts[0][:120]}...")

# ── Embed ─────────────────────────────────────────────────────────────────────
print(f"\n🔢 Loading embedding model: {EMBED_MODEL}")
embedder   = SentenceTransformer(EMBED_MODEL)

print(f"⚙️  Embedding {len(texts)} items...")
embeddings = embedder.encode(texts, show_progress_bar=True,
                              batch_size=64, normalize_embeddings=True)

print(f"   Embedding shape: {embeddings.shape}")   # (N, 384)

# ── Build FAISS index (cosine similarity via normalized dot product) ───────────
dim   = embeddings.shape[1]
index = faiss.IndexFlatIP(dim)        # Inner Product = cosine when normalized
index.add(embeddings.astype(np.float32))

print(f"\n🗂️  FAISS index built | {index.ntotal} vectors | dim: {dim}")

# ── Save index + metadata ─────────────────────────────────────────────────────
faiss.write_index(index, INDEX_OUT)

# Save metadata (full item dicts) for retrieval
with open(META_OUT, "wb") as f:
    pickle.dump(menu, f)

print(f"✅ Saved index  → {INDEX_OUT}")
print(f"✅ Saved metadata → {META_OUT}")
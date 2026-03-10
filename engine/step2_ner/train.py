import json
import random
import spacy
from spacy.tokens import DocBin
from spacy.training import Example
from spacy.util import minibatch, compounding
from pathlib import Path
from collections import Counter

# ── Config ────────────────────────────────────────────────────────────────────
DATA_PATH  = "../dataset/ner_dataset.json"
MODEL_OUT  = "./model_ner"
EPOCHS     = 30
DROPOUT    = 0.2
SEED       = 42
EVAL_SPLIT = 0.2

random.seed(SEED)

# ── Load data ─────────────────────────────────────────────────────────────────
with open(DATA_PATH, "r", encoding="utf-8") as f:
    raw = json.load(f)

print(f"📊 Loaded {len(raw)} NER samples")

all_data      = []
label_counter = Counter()

for item in raw:
    text     = item["text"]
    entities = [(e["start"], e["end"], e["label"]) for e in item["entities"]]
    all_data.append((text, {"entities": entities}))
    for e in item["entities"]:
        label_counter[e["label"]] += 1

print(f"\n🏷️  Entity types ({len(label_counter)}):")
for label, count in sorted(label_counter.items(), key=lambda x: -x[1]):
    print(f"   {label}: {count}")

# ── Train / val split ─────────────────────────────────────────────────────────
random.shuffle(all_data)
split      = int(len(all_data) * (1 - EVAL_SPLIT))
train_data = all_data[:split]
val_data   = all_data[split:]
print(f"\n✅ Train: {len(train_data)} | Val: {len(val_data)}")

# ── Build BLANK model (no download needed, works with mixed languages) ────────
print("\n🔧 Building blank NER model (language-agnostic)...")
nlp = spacy.blank("en")        # blank = tokenizer only, no pretrained vectors
ner = nlp.add_pipe("ner", last=True)

for label in label_counter:
    ner.add_label(label)

print(f"   Labels added: {list(label_counter.keys())}")

# ── Filter misaligned spans ───────────────────────────────────────────────────
def make_examples(data, nlp):
    examples = []
    skipped  = 0
    for text, annot in data:
        doc = nlp.make_doc(text)
        try:
            example = Example.from_dict(doc, annot)
            examples.append(example)
        except Exception:
            skipped += 1
    if skipped:
        print(f"  ⚠️  Skipped {skipped} misaligned samples")
    return examples

# ── Initialize & train ────────────────────────────────────────────────────────
nlp.initialize(lambda: make_examples(train_data[:100], nlp))

print(f"\n🚀 Training | {EPOCHS} epochs | dropout: {DROPOUT}\n")

best_f1    = 0.0
best_epoch = 0

for epoch in range(1, EPOCHS + 1):
    random.shuffle(train_data)
    losses   = {}
    examples = make_examples(train_data, nlp)
    batches  = minibatch(examples, size=compounding(4.0, 32.0, 1.001))

    for batch in batches:
        nlp.update(batch, drop=DROPOUT, losses=losses)

    # Evaluate
    val_examples = make_examples(val_data, nlp)
    scores       = nlp.evaluate(val_examples)
    f1           = scores["ents_f"]
    p            = scores["ents_p"]
    r            = scores["ents_r"]

    marker = ""
    if f1 > best_f1:
        best_f1    = f1
        best_epoch = epoch
        nlp.to_disk(MODEL_OUT)
        marker = "  ← best"

    if epoch % 5 == 0 or epoch == 1 or marker:
        print(f"Epoch {epoch:3d} | loss: {losses.get('ner', 0):.3f} | "
              f"P: {p:.3f}  R: {r:.3f}  F1: {f1:.3f}{marker}")

print(f"\n✅ Best F1: {best_f1:.3f} at epoch {best_epoch}")
print(f"   Model saved to {MODEL_OUT}/")

# ── Per-entity breakdown ──────────────────────────────────────────────────────
print("\n📈 Per-entity scores on validation set:")
best_nlp     = spacy.load(MODEL_OUT)
val_examples = make_examples(val_data, best_nlp)
scores       = best_nlp.evaluate(val_examples)

if "ents_per_type" in scores:
    print(f"\n  {'Entity':<12} {'Precision':>10} {'Recall':>8} {'F1':>8}")
    print("  " + "─" * 42)
    for ent_type, s in sorted(scores["ents_per_type"].items()):
        print(f"  {ent_type:<12} {s['p']:>10.3f} {s['r']:>8.3f} {s['f']:>8.3f}")
    print(f"\n  Overall       {scores['ents_p']:>10.3f} {scores['ents_r']:>8.3f} {scores['ents_f']:>8.3f}")
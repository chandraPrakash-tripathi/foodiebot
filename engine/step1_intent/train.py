import json
import numpy as np
import torch
from torch.utils.data import Dataset
from transformers import (
    DistilBertTokenizerFast,
    DistilBertForSequenceClassification,
    TrainingArguments,
    Trainer,
)
from sklearn.model_selection import train_test_split
from sklearn.metrics import f1_score, accuracy_score
from sklearn.utils.class_weight import compute_class_weight
from collections import Counter

# ── Config 
DATA_PATH  = "../dataset/intent_classification_dataset.json"
MODEL_OUT  = "./model_intent"
BASE_MODEL = "distilbert-base-uncased"
MAX_LEN    = 64
BATCH_SIZE = 16
EPOCHS     = 12       # ↑ from 5
LR         = 3e-5     # slightly lower, more stable
SEED       = 42

# ── Load & inspect
with open(DATA_PATH, "r") as f:
    raw = json.load(f)

texts   = [d["query"]  for d in raw]
intents = [d["intent"] for d in raw]

labels_list = sorted(set(intents))
label2id = {l: i for i, l in enumerate(labels_list)}
id2label = {i: l for l, i in label2id.items()}

print(f"\n Dataset: {len(texts)} samples | {len(labels_list)} intents")
counts = Counter(intents)
print(" Low-sample intents (<20):")
for label, count in sorted(counts.items(), key=lambda x: x[1]):
    flag = " " if count < 20 else ""
    print(f"   {label}: {count}{flag}")

ids = [label2id[i] for i in intents]

X_train, X_val, y_train, y_val = train_test_split(
    texts, ids, test_size=0.2, random_state=SEED, stratify=ids
)
print(f"\n Train: {len(X_train)} | Val: {len(X_val)}")

# ── Class weights (fixes imbalance) 
class_weights = compute_class_weight(
    class_weight="balanced",
    classes=np.array(range(len(labels_list))),
    y=y_train
)
class_weights_tensor = torch.tensor(class_weights, dtype=torch.float)
print(f"\n  Class weights computed (range: {class_weights.min():.2f} – {class_weights.max():.2f})")

# ── Tokenizer 
tokenizer = DistilBertTokenizerFast.from_pretrained(BASE_MODEL)

class IntentDataset(Dataset):
    def __init__(self, texts, labels):
        self.enc    = tokenizer(texts, truncation=True, padding=True,
                                max_length=MAX_LEN, return_tensors="pt")
        self.labels = torch.tensor(labels)

    def __len__(self):
        return len(self.labels)

    def __getitem__(self, idx):
        return {k: v[idx] for k, v in self.enc.items()} | {"labels": self.labels[idx]}

train_ds = IntentDataset(X_train, y_train)
val_ds   = IntentDataset(X_val,   y_val)

# ── Custom Trainer with weighted loss 
class WeightedTrainer(Trainer):
    def compute_loss(self, model, inputs, return_outputs=False, **kwargs):
        labels  = inputs.pop("labels")
        outputs = model(**inputs)
        logits  = outputs.logits
        loss_fn = torch.nn.CrossEntropyLoss(
            weight=class_weights_tensor.to(logits.device)
        )
        loss = loss_fn(logits, labels)
        return (loss, outputs) if return_outputs else loss

# ── Model ──
model = DistilBertForSequenceClassification.from_pretrained(
    BASE_MODEL,
    num_labels=len(labels_list),
    id2label=id2label,
    label2id=label2id,
)

# ── Metrics 
def compute_metrics(eval_pred):
    logits, labels = eval_pred
    preds = np.argmax(logits, axis=-1)
    acc   = accuracy_score(labels, preds)
    f1_w  = f1_score(labels, preds, average="weighted")
    f1_m  = f1_score(labels, preds, average="macro")   # macro = fairer for imbalanced
    return {"accuracy": acc, "f1_weighted": f1_w, "f1_macro": f1_m}

# ── Training args 
total_steps  = (len(train_ds) // BATCH_SIZE) * EPOCHS
warmup_steps = total_steps // 10   # 10% warmup

args = TrainingArguments(
    output_dir=MODEL_OUT,
    num_train_epochs=EPOCHS,
    per_device_train_batch_size=BATCH_SIZE,
    per_device_eval_batch_size=BATCH_SIZE,
    learning_rate=LR,
    warmup_steps=warmup_steps,
    weight_decay=0.01,              # regularization
    evaluation_strategy="epoch",
    save_strategy="epoch",
    load_best_model_at_end=True,
    metric_for_best_model="f1_macro",   # macro better for imbalanced
    greater_is_better=True,
    logging_dir="./logs",
    logging_steps=20,
    seed=SEED,
    report_to="none",               # disable wandb
)

# ── Train ──
trainer = WeightedTrainer(
    model=model,
    args=args,
    train_dataset=train_ds,
    eval_dataset=val_ds,
    compute_metrics=compute_metrics,
)

print(f"\n Training | {EPOCHS} epochs | warmup: {warmup_steps} steps\n")
trainer.train()

# ── Save ───
trainer.save_model(MODEL_OUT)
tokenizer.save_pretrained(MODEL_OUT)

with open(f"{MODEL_OUT}/label_map.json", "w") as f:
    json.dump({"label2id": label2id, "id2label": id2label}, f, indent=2)

print(f"\nDone! Model saved to {MODEL_OUT}/")

# ── Final eval summary
print("\nPer-intent evaluation on validation set:")
from sklearn.metrics import classification_report

val_preds = trainer.predict(val_ds)
pred_ids  = np.argmax(val_preds.predictions, axis=-1)
print(classification_report(
    y_val, pred_ids,
    target_names=labels_list,
    digits=2,
    zero_division=0
))
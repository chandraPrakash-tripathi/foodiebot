import json
import torch
from transformers import DistilBertTokenizerFast, DistilBertForSequenceClassification
import torch.nn.functional as F

MODEL_PATH = "./model_intent"

tokenizer = DistilBertTokenizerFast.from_pretrained(MODEL_PATH)
model     = DistilBertForSequenceClassification.from_pretrained(MODEL_PATH)
model.eval()

with open(f"{MODEL_PATH}/label_map.json") as f:
    maps = json.load(f)
id2label = {int(k): v for k, v in maps["id2label"].items()}

def predict_intent(text: str) -> dict:
    enc = tokenizer(text, return_tensors="pt",
                    truncation=True, max_length=64)
    with torch.no_grad():
        logits = model(**enc).logits
    probs     = F.softmax(logits, dim=-1)[0]
    pred_id   = probs.argmax().item()
    confidence = probs[pred_id].item()
    return {
        "text":       text,
        "intent":     id2label[pred_id],
        "confidence": round(confidence, 4),
        "all_scores": {id2label[i]: round(p.item(), 4)
                       for i, p in enumerate(probs)},
    }

if __name__ == "__main__":
    test_queries = [
        "I want spicy noodles",
        "What vegetarian options do you have?",
        "Can I get the bill please",
        "Do you have gluten free pasta?",
        "What's the price of the burger?",
    ]
    print("\n Intent Predictions:\n" + "─" * 50)
    for q in test_queries:
        result = predict_intent(q)
        print(f"Query     : {result['text']}")
        print(f"Intent    : {result['intent']}  (conf: {result['confidence']})")
        print()
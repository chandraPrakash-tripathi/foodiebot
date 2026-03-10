# save as check_data.py and run it
import json
from collections import Counter

with open("../dataset/intent_classification_dataset.json") as f:
    data = json.load(f)

intents = [d["intent"] for d in data]
print(f"Total samples: {len(data)}")
print(f"\nSamples per intent:")
for intent, count in sorted(Counter(intents).items()):
    print(f"  {intent}: {count}")
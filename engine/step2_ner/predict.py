import spacy
import json

MODEL_PATH = "./model_ner"

#  Load 
nlp = spacy.load(MODEL_PATH)
print(f" NER model loaded | Labels: {nlp.get_pipe('ner').labels}\n")

#  Predict 
def extract_entities(text: str) -> dict:
    doc = nlp(text)
    entities = [
        {
            "text":  ent.text,
            "label": ent.label_,
            "start": ent.start_char,
            "end":   ent.end_char,
        }
        for ent in doc.ents
    ]
    return {"text": text, "entities": entities}

#  Quick test 
if __name__ == "__main__":
    test_queries = [
        "I want spicy pasta with extra cheese",
        "Can I get a vegan burger without onions?",
        "Something creamy and Italian under 20 dollars",
        "I need a gluten free dessert",
        "Grilled chicken with low calories please",
    ]

    print(" NER Predictions:\n" + "─" * 50)
    for q in test_queries:
        result = extract_entities(q)
        print(f"Query   : {result['text']}")
        if result["entities"]:
            for e in result["entities"]:
                print(f"  [{e['label']}] '{e['text']}' (chars {e['start']}–{e['end']})")
        else:
            print("  (no entities found)")
        print()
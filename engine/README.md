# Create README
New-Item README.md

# Add content
Set-Content README.md @"
# 🍽️ FoodieBot — Restaurant AI Chatbot

ML-powered restaurant ordering assistant using:
- **Intent Classification** — DistilBERT (94% accuracy, 32 intents)
- **Entity Extraction** — spaCy NER (99.9% F1, 6 entity types)
- **Semantic Search** — Sentence-Transformers + FAISS
- **Response Generation** — LLaMA 3.2 via Ollama

## Stack
- Python 3.11
- FastAPI + Streamlit
- HuggingFace Transformers
- spaCy, FAISS, Ollama

## Run
\`\`\`bash
# Terminal 1 - FastAPI
cd step5_api && python main.py

# Terminal 2 - Streamlit  
cd step5_api && streamlit run streamlit_app.py
\`\`\`
"@

# Commit README
git add README.md
git commit -m "Add README"
git push
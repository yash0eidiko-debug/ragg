## RAG Chatbot

This app uses Groq for chat generation with `qwen/qwen3.8-27b` and a local
Hugging Face embedding model for retrieval.

### Setup

1. Install dependencies:

	```bash
	pip install -r requirements.txt
	```

2. Copy `.env.example` to `.env` and set `GROQ_API_KEY`.

3. Start the app:

	```bash
	streamlit run app.py
	```

The migrated configuration uses the `enterprise_rag_groq` collection because
embedding dimensions differ from the previous Gemini collection. Upload and
index the documents again before querying the knowledge base.

# 🧠 Smart Multi-Lingual FAQ Chatbot

This project was built for the **CodeAlpha NLP Internship**. It is a full-stack, multi-tenant AI chatbot designed to understand and match customer queries in multiple languages—including low-resource languages like Moroccan Darija (Arabizi), Standard Arabic, and French—using advanced NLP techniques.

## 🚀 Features & Architecture

- **Semantic Search Engine (NLP):** Uses Hugging Face's `paraphrase-multilingual-MiniLM-L12-v2` SentenceTransformer to encode FAQs and user queries into dense vectors.
- **Cosine Similarity Matching:** Replaces traditional keyword-matching with mathematical intent-matching. It calculates the cosine similarity between the user's input and the database vectors to find the most accurate answer.
- **Multi-Tenant SaaS Dashboard:** Companies can log in securely and manage their own specific FAQs.
- **Smart Data Splitting:** Implemented custom logic to split multi-lingual FAQ "seeds" to prevent vector dilution, ensuring high accuracy even when mixing Darija and French.

## 🛠️ Tech Stack

- **AI / NLP:** Python, `sentence-transformers`, `PyTorch`
- **Backend:** FastAPI (Python), Uvicorn
- **Frontend:** React, TypeScript, Vite, React Router
- **Database:** MongoDB Atlas (NoSQL)
- **Authentication:** Firebase Auth & Firebase Admin SDK

## ⚙️ How to Run Locally

### 1. Backend Setup
```bash
cd backend
python -m venv venv
# Activate venv (Windows: venv\Scripts\activate | Mac/Linux: source venv/bin/activate)
pip install -r requirements.txt

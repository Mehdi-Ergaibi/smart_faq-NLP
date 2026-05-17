import os
import certifi
from fastapi import FastAPI, HTTPException, Depends, Header
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from pymongo import MongoClient
import firebase_admin
from firebase_admin import credentials, auth
from dotenv import load_dotenv

# --- Bring back your AI imports! ---
from sentence_transformers import SentenceTransformer, util

load_dotenv()
app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 1. Initialize MongoDB (Securely)
MONGO_URI = os.getenv("MONGO_URI")
# Just need this one line for the client!
client = MongoClient(MONGO_URI, tlsCAFile=certifi.where())
db = client["smart_faq_db"]

# 2. Initialize the AI Model (The Brain)
print("Loading AI Model...")
model = SentenceTransformer('paraphrase-multilingual-MiniLM-L12-v2')
print("AI Model Loaded!")

# 3. Initialize Firebase Admin
cred = credentials.Certificate("./svc.json") 
firebase_admin.initialize_app(cred)


# ==========================================
#        SECURITY & DASHBOARD ROUTES
# ==========================================

def verify_firebase_token(authorization: str = Header(...)):
    try:
        token = authorization.split("Bearer ")[1]
        decoded_token = auth.verify_id_token(token)
        return decoded_token["uid"]
    except Exception as e:
        raise HTTPException(status_code=401, detail="Invalid auth token")

class NewFaq(BaseModel):
    question: str
    answer: str

@app.post("/api/faqs")
async def create_faq(faq: NewFaq, client_id: str = Depends(verify_firebase_token)):
    new_doc = {
        "clientId": client_id, # Saves using the exact Firebase UID
        "question": faq.question,
        "answer": faq.answer
    }
    db.faqs.insert_one(new_doc)
    return {"message": "FAQ added successfully"}

@app.get("/api/admin/stats")
async def get_stats(client_id: str = Depends(verify_firebase_token)):
    YOUR_ADMIN_UID = "put_your_uid_here"
    if client_id != YOUR_ADMIN_UID:
        raise HTTPException(status_code=403, detail="Not authorized")
    
    total_companies = len(db.faqs.distinct("clientId"))
    total_faqs = db.faqs.count_documents({})
    
    return {
        "total_companies": total_companies,
        "total_faqs": total_faqs
    }


# ==========================================
#          THE AI CHATBOT ROUTE
# ==========================================

class AskRequest(BaseModel):
    client_id: str
    user_question: str

@app.post("/api/ask")
async def ask_question(req: AskRequest):
    # 1. Fetch only the FAQs for this specific client ID
    client_faqs = list(db.faqs.find({"clientId": req.client_id}))
    
    if not client_faqs:
        raise HTTPException(status_code=404, detail="No FAQs found for this client.")
    
    # 2. THE FIX: Split the giant string into individual questions!
    all_variations = []
    faq_mapping = [] # We need to remember which answer belongs to which split question
    
    for faq in client_faqs:
        # Split the string every time there is a question mark
        raw_questions = faq["question"].split("?")
        
        for q in raw_questions:
            clean_q = q.strip()
            if clean_q: # If it's not empty, add it to our list
                all_variations.append(clean_q)
                faq_mapping.append(faq["answer"]) # Attach the parent answer
    
    # 3. Turn the individual, separated text into math
    faq_embeddings = model.encode(all_variations, convert_to_tensor=True)
    user_embedding = model.encode(req.user_question, convert_to_tensor=True)
    
    # 4. Find the best match among all the small variations
    cosine_scores = util.cos_sim(user_embedding, faq_embeddings)
    best_match_index = cosine_scores.argmax().item()
    best_score = cosine_scores[0][best_match_index].item()
    
    print(f"DEBUG - Top Match Score: {best_score}") # Helpful for you to see in terminal!
    
    # 5. Our Safety Net (Lowered slightly to 0.45 because Arabizi spelling varies wildly!)
    if best_score > 0.45:
        return {
            "match_score": round(best_score, 2),
            "answer": faq_mapping[best_match_index] # Return the mapped answer
        }
    else:
        return {
            "match_score": round(best_score, 2),
            "answer": "Désolé, je n'ai pas compris votre question. Pouvez-vous reformuler ? / سمح ليا مفهمتش السؤال، ممكن تعاود بطريقة خرى؟"
        }
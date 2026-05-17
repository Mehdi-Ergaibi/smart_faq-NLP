import os
from dotenv import load_dotenv
from pymongo import MongoClient

load_dotenv()
MONGO_URI = os.getenv("MONGO_URI")
client = MongoClient(MONGO_URI)
db = client["smart_faq_db"]

client_id = "client_001_lawyer"

# 1. Clear the old dummy data for this client
db.faqs.delete_many({"clientId": client_id})

# 2. Insert the new "Multi-lingual" optimized data
faqs = [
    {
        "clientId": client_id,
        "question": "What are your hourly rates?",
        "answer": "Our standard consultation fee is $200 per hour."
    },
    {
        # We add the Darija variation pointing to the same answer!
        "clientId": client_id,
        "question": "bch7al sa3a d l'avocat? ch7al taman?",
        "answer": "Our standard consultation fee is $200 per hour."
    },
    {
        # We add the French variation pointing to the same answer!
        "clientId": client_id,
        "question": "Combien coûte une heure de consultation ?",
        "answer": "Our standard consultation fee is $200 per hour."
    },
    {
        "clientId": client_id,
        "question": "Où se trouve votre cabinet ?",
        "answer": "Nous sommes situés au centre-ville, bâtiment A."
    }
]

db.faqs.insert_many(faqs)
print("Database updated with Darija and French support!")
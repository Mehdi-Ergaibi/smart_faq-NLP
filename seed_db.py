import os
from dotenv import load_dotenv
from pymongo import MongoClient

load_dotenv()

MONGO_URI = os.getenv("MONGO_URI")
client = MongoClient(MONGO_URI)
db = client["smart_faq_db"]

# example client
client_id = "client_001_lawyer"
db.clients.insert_one({
    "_id": client_id,
    "name": "Acme Legal Services",
    "domain": "acmelegal.com"
})

#their FAQs
faqs = [
    {
        "clientId": client_id,
        "question": "What are your hourly rates?",
        "answer": "Our standard consultation fee is $200 per hour."
    },
    {
        "clientId": client_id,
        "question": "Où se trouve votre cabinet ?",
        "answer": "Nous sommes situés au centre-ville, bâtiment A."
    }
]

db.faqs.insert_many(faqs)
print("Database seeded successfully!")
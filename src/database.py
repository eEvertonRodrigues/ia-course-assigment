import os
from pymongo import MongoClient

def get_database():
    mongodb_url = os.getenv("MONGODB_URL", "mongodb://localhost:27017/")
    client = MongoClient(mongodb_url)
    db = client["agricultural_chatbot"]
    return db

db = get_database()

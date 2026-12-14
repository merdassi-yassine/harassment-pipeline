import os

from fastapi import FastAPI, Query
from pymongo import MongoClient

MONGO_URI = os.getenv("MONGO_URI", "mongodb://localhost:27017")

app = FastAPI()
client = MongoClient(MONGO_URI)
collection = client["harassment_db"]["tweets"]


@app.get("/")
def home():
    return "Bienvenue dans l'API de détection de harcèlement !"


@app.get("/tweets")
def get_tweets(skip: int = Query(0, ge=0), limit: int = Query(10, ge=1, le=100)):
    return list(collection.find({}, {"_id": 0}).skip(skip).limit(limit))


@app.get("/stats")
def get_stats():
    total = collection.count_documents({})

    types = collection.aggregate([
        {"$group": {"_id": "$cyberbullying_type", "count": {"$sum": 1}}}
    ])
    by_type = {t["_id"]: t["count"] for t in types}

    avg = list(collection.aggregate([
        {"$group": {"_id": None, "avg_length": {"$avg": "$tweet_length"}}}
    ]))
    avg_length = round(avg[0]["avg_length"], 2) if avg else 0

    return {
        "total_tweets": total,
        "tweets_by_type": by_type,
        "avg_tweet_length": avg_length,
    }

import os
import re
import uuid
from datetime import datetime, timezone

import pandas as pd
from pymongo import MongoClient

CSV_PATH = os.getenv("CSV_PATH", "data/cyberbullying_tweets.csv")
MONGO_URI = os.getenv("MONGO_URI", "mongodb://localhost:27017")


def clean_tweet(text):
    text = str(text).lower()
    text = re.sub(r"@\w+", " ", text)
    text = re.sub(r"http\S+|www\.\S+", " ", text)
    text = re.sub(r"[^\w\s]", " ", text)
    text = re.sub(r"\s+", " ", text).strip()
    return text


def clean_data(path):
    df = pd.read_csv(path)
    df = df.drop_duplicates()

    df["cleaned_tweet_text"] = df["tweet_text"].apply(clean_tweet)
    df = df[df["cleaned_tweet_text"] != ""]
    df = df.drop_duplicates(subset=["cleaned_tweet_text", "cyberbullying_type"])

    df["tweet_length"] = df["cleaned_tweet_text"].str.len()
    df["tweet_id"] = [str(uuid.uuid4()) for _ in range(len(df))]
    df["ingestion_date"] = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")

    return df[["tweet_id", "cleaned_tweet_text", "cyberbullying_type", "tweet_length", "ingestion_date"]]


def load_data(df):
    client = MongoClient(MONGO_URI)
    collection = client["harassment_db"]["tweets"]
    collection.delete_many({})
    collection.insert_many(df.to_dict("records"))
    count = collection.count_documents({})
    client.close()
    return count


def main():
    df = clean_data(CSV_PATH)
    count = load_data(df)
    print(f"{count} tweets inseres dans harassment_db.tweets")


if __name__ == "__main__":
    main()

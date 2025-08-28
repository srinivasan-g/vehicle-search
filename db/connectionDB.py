from pymongo import MongoClient
import requests
from datetime import datetime
import os
from dotenv import load_dotenv

load_dotenv()


class MongoDBConnection:
    db_name = os.getenv("DB_NAME")
    url = os.getenv("CONNECT_DB")
    
    def __init__(self):
        self.client = MongoClient(self.url)
        self.db = self.client[self.db_name]
        self.collection = self.db["pages"]
        self.user_collection = self.db["users"]

    def get_collection(self, collection_name):
        return self.db[collection_name]

    def saveWebPage(self, url, data, make, model):
        doc = {
                    "url": url,
                    "data": data,
                    "make": make,
                    "model": model,
                    "saved_at": datetime.now()
            }
        try:
            existing = self.collection.find_one({"make": make, "model": model})
            if existing:
                print("Document already exists.")

                result = self.collection.update_one({"_id": existing["_id"]}, {"$set": {"data": data, "saved_at": datetime.now()}})
                print(f"Page updated with ID: {result.upserted_id}")
                return result.upserted_id
            else:
                try:
                    
                    result = self.collection.insert_one(doc)
                    print(f"Page saved with ID: {result.inserted_id}")
                    return result.inserted_id

                except Exception as e:
                    print(f"Error saving page: {e}")
                    return None
        except Exception as e:
            print(f"Error checking existing document: {e}")
            return None
        
    def saveUser(self, user_data):
        try:
            user_dict = user_data.dict()
            result = self.user_collection.insert_one(user_dict)
            print(f"User saved with ID: {result.inserted_id}")
            return result.inserted_id
        except Exception as e:
            print(f"Error saving user: {e}")
            return None

    def get_vehicle(self, make, model):
        return self.collection.find_one({"make": make, "model": model})

    def get_user(self, username):
        return self.user_collection.find_one({"username": username})
    
    
    def close_connection(self):
        self.client.close()
from motor.motor_asyncio import AsyncIOMotorClient
import os

MONGO_URI = os.environ.get("MONGO_URI", "mongodb://localhost:27017")
DB_NAME = os.environ.get("DB_NAME", "myapp")

client: AsyncIOMotorClient = None
db = None

def connect_to_mongo():
    global client, db
    client = AsyncIOMotorClient(MONGO_URI)
    db = client[DB_NAME]
    print("Mongo connected")

def close_mongo_connection():
    global client
    if client:
        client.close()
        print("Mongo disconnected")

def get_db():
    return db
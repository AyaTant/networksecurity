"""Quick connectivity check for the MongoDB Atlas cluster.

Reads the connection string from the MONGODB_URL_KEY environment variable
(set it in a local .env file; see .env.example). Never hard-code credentials.
"""
import os

import certifi
from dotenv import load_dotenv
from pymongo.mongo_client import MongoClient
from pymongo.server_api import ServerApi

load_dotenv()
uri = os.getenv("MONGODB_URL_KEY")
if not uri:
    raise SystemExit("MONGODB_URL_KEY is not set. Copy .env.example to .env and fill it in.")

client = MongoClient(uri, server_api=ServerApi("1"), tlsCAFile=certifi.where())

try:
    client.admin.command("ping")
    print("Pinged your deployment. You successfully connected to MongoDB!")
except Exception as e:
    print(e)

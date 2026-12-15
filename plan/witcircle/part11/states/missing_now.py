"""Every state's notes for a round or year still missing (what is left to find)."""
import os

from dotenv import load_dotenv
from pymongo import MongoClient

load_dotenv("/app/backend/.env")
d = MongoClient(os.environ["MONGO_URL"])[os.environ.get("DB_NAME", "test_database")]
for n in d.wc_college_notes.find({"kind": {"$regex": "missing|absent|hold"}}).sort([("state", 1), ("year", 1)]):
    print(f"{n.get('state', '?'):26} {n.get('year', '')!s:5} {n.get('round', '')!s:14} {n['kind']:15} {str(n.get('text', ''))[:150]}")

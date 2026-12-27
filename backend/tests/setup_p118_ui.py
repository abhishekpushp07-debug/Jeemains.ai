"""P118 UI setup: a throwaway 60000002xx account (is_test) signed in, then reset by number; prints tokens as JSON."""
import json
import os
import random

import pymongo
import requests
from dotenv import dotenv_values, load_dotenv

load_dotenv("/app/frontend/.env")
B = os.environ["EXPO_PUBLIC_BACKEND_URL"].rstrip("/") + "/api"
ENV = dotenv_values("/app/backend/.env")
M = pymongo.MongoClient(ENV["MONGO_URL"])[ENV["DB_NAME"]]
while True:
    phone = "60000002" + str(random.randint(10, 99))
    if not M.accounts.find_one({"phone": phone, "deleted_at": None}):
        break
r = requests.post(f"{B}/account/create", json={"name": "TEST UiReset", "phone": phone, "pin": "4826", "pin2": "4826"})
assert r.status_code == 201, r.text
M.accounts.update_one({"phone": phone, "deleted_at": None}, {"$set": {"is_test": True}})
old = r.json()["token"]
f = requests.post(f"{B}/account/forgot-pin", json={"phone": phone, "pin": "1593", "pin2": "1593"})
assert f.status_code == 200, f.text
new = requests.post(f"{B}/account/signin", json={"phone": phone, "pin": "1593"}).json()["token"]
normal = requests.post(f"{B}/account/signin", json={"phone": "6000000103", "pin": "3579"}).json()["token"]
print(json.dumps({"phone": phone, "old": old, "new": new, "normal": normal}))

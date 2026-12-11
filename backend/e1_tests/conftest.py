import json, glob, os, pytest
from pymongo import MongoClient
REF="/app/jeelive_reference"
@pytest.fixture(scope="session")
def db():
    return MongoClient(os.environ.get("MONGO_URL","mongodb://localhost:27017"))[os.environ.get("DB_NAME","test_database")]
@pytest.fixture(scope="session")
def src():
    rows=[]
    for f in sorted(glob.glob(REF+"/backend/rapidfire/cards/*.json"))+sorted(glob.glob(REF+"/neetlive/content/cards/*.json")):
        d=json.load(open(f)); d=d if isinstance(d,list) else d.get("cards",[])
        for c in d: rows.append((f,c))
    return rows

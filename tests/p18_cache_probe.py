# Phase 18: read-only probe - stored PDF/PNG in tejas_analysis (rendered before palette change?) + TEST students' released attempts
import os, asyncio
from dotenv import load_dotenv
from motor.motor_asyncio import AsyncIOMotorClient
load_dotenv('/app/backend/.env')
db = AsyncIOMotorClient(os.environ['MONGO_URL'])[os.environ['DB_NAME']]


async def main():
    c = db.tejas_analysis
    print('docs', await c.count_documents({}), 'with pdf', await c.count_documents({'pdf': {'$exists': True}}), 'with png', await c.count_documents({'png': {'$exists': True}}))
    for uid in ('c9ea206f-2dd1-4a1e-a9e0-fe5498ea1e11', '3c75a800-c0c7-434c-ae8e-98ed34f9d112'):
        docs = await c.find({'user_id': uid}, {'_id': 1, 'pdf': {'$size': []} if False else 1}).to_list(50) if False else await c.find({'user_id': uid}, {'_id': 1}).to_list(50)
        print(uid[:8], [d['_id'] for d in docs])
        for d in await c.find({'user_id': uid, '$or': [{'pdf': {'$exists': True}}, {'png': {'$exists': True}}]}, {'_id': 1}).to_list(50):
            print('  stored file', d['_id'])
asyncio.run(main())

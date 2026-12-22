import os,asyncio,re
from motor.motor_asyncio import AsyncIOMotorClient
from dotenv import load_dotenv; load_dotenv('/app/backend/.env')
RX={"$regex":"^g:tscheck-p97u-"}
async def m():
    db=AsyncIOMotorClient(os.environ['MONGO_URL'])[os.environ['DB_NAME']]
    rooms=[r["room_id"] async for r in db.match_rooms.find({"seats.uid":RX},{"room_id":1})]
    cups=[c["cup_id"] async for c in db.match_cups.find({"players.uid":RX},{"cup_id":1})]
    gangs=[g["id"] async for g in db.rf_gangs.find({"members.uid":RX},{"id":1})]
    out={}
    out['inbox']=(await db.match_duel_inbox.delete_many({"$or":[{"room_id":{"$in":rooms}},{"from_name":{"$regex":"tscheck-p97u"}}]})).deleted_count
    out['rooms']=(await db.match_rooms.delete_many({"room_id":{"$in":rooms}})).deleted_count
    out['duels']=(await db.match_duels.delete_many({"$or":[{"cup_id":{"$in":cups}},{"seats.uid":RX}]})).deleted_count
    out['cups']=(await db.match_cups.delete_many({"cup_id":{"$in":cups}})).deleted_count
    out["gang_record"]=(await db.match_gang_record.delete_many({"$or":[{"_id":{"$in":gangs}},{"name":{"$regex":"^tscheck [AB] "}}]})).deleted_count
    out['gangs']=(await db.rf_gangs.delete_many({"id":{"$in":gangs}})).deleted_count
    out['friends']=(await db.rf_friends.delete_many({"$or":[{"uid":RX},{"fid":RX}]})).deleted_count
    out['blocks']=(await db.rf_blocks.delete_many({"$or":[{"uid":RX},{"bid":RX},{"blocked":RX},{"target":RX}]})).deleted_count
    out['night_seats']=(await db.match_night_seats.delete_many({"uid":RX})).deleted_count
    left={k:await db[c].count_documents(q) for k,c,q in [("rooms","match_rooms",{"seats.uid":RX}),("cups","match_cups",{"players.uid":RX}),("duels","match_duels",{"seats.uid":RX}),("gangs","rf_gangs",{"members.uid":RX})]}
    print('deleted',out,'left',left)
asyncio.run(m())

import os,uuid,sys
sys.path.insert(0,'.')
import tejas_storage as t, httpx
b=os.environ.get('SUPABASE_BUCKET','')
print('bucket_is_neetlive-test:', b=='neetlive-test', 'bucket_name():',t.bucket_name())
data=os.urandom(2048)
p=f"health/tscheck-p114-{uuid.uuid4().hex[:8]}.bin"
ref=t.put_object(p,data,'application/octet-stream')
r=ref if isinstance(ref,str) else ref.get('path') if isinstance(ref,dict) else str(ref)
print('ref:',str(ref)[:120])
print('starts_sb_bucket:', str(r).startswith(f"sb://{b}/"))
got=t.get_object(ref)
gb=got[0] if isinstance(got,tuple) else got
print('readback_identical:', gb==data)
key=os.environ.get('SUPABASE_SECRET_KEY') or os.environ.get('SUPABASE_SERVICE_ROLE_KEY')
url=os.environ['SUPABASE_URL'].rstrip('/')
obj=str(r).split(f"sb://{b}/",1)[1]
folder,name=obj.rsplit('/',1)
h={'Authorization':'Bearer '+key,'apikey':key}
l=httpx.post(f"{url}/storage/v1/object/list/{b}",headers=h,json={'prefix':folder,'search':name,'limit':10})
print('list:',l.status_code,[o['name'] for o in l.json()] if l.status_code==200 else l.text[:100])
d=httpx.request('DELETE',f"{url}/storage/v1/object/{b}",headers=h,json={'prefixes':[obj]})
print('delete:',d.status_code)
l=httpx.post(f"{url}/storage/v1/object/list/{b}",headers=h,json={'prefix':folder,'search':name})
print('after_delete_list:',l.json())

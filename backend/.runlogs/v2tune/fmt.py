import sys,json
for f in sys.argv[1:]:
  for l in open(f):
    try: d=json.loads(l)
    except: continue
    p=d['probe']
    print(p.get('swipe',1500),{k:v for k,v in p.get('tv6',{}).items()},json.dumps([list(x.values()) for x in p.get('ice',[])]), ' | '.join(f"{k[:3]}: {v['clear_rate']}/{v['median_cleared_elapsed_of_limit']} mv{v.get('cleared_moves_median')} to{v.get('cleared_with_timeout')} d{v['deck_facts_median']} i{v['invariant_fail']}" for k,v in d['res'].items()))

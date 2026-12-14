import sys, collections, json
sys.path.insert(0, '/app/plan/witcircle/part11/states')
import pymupdf, pdfplumber, pb_cut as P
doc = pymupdf.open(P.SHEET)
a, oa = P.sheet(lambda i: P.tables_a(doc[i]), len(doc))
with pdfplumber.open(P.SHEET) as pl:
    b, ob = P.sheet(lambda i: pl.pages[i].dedupe_chars().extract_tables(), len(pl.pages))
ca, cb = collections.Counter(a), collections.Counter(b)
print('only a', list((ca-cb).items())[:20])
print('only b', list((cb-ca).items())[:20])
print('odd', oa[:5], ob[:5])
print('none quota', [r for r in a if P.quota_of(r[3]) is None][:20])
print(collections.Counter((r[0], r[3]) for r in a))

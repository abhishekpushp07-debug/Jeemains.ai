"""Independent spot-check P126 (tester): served rows vs official PDFs, header-aware."""
import random, re, subprocess, httpx
B="http://localhost:8001/api/rank/neet/state"; D="/app/backend/data/rank/pdfs/p126/"
BRF={"R2":"BR_UGMAC25_SOCRANK.pdf","R3":"BR_REV_UGMAC25_TOCRANK.pdf","STRAY":"BR_UGMAC25_SVR_OCRANK.pdf"}
KLF={"P1":"KL_mbbs_lrank_final.pdf","P2":"KL_mbbs_lrank_p2_final.pdf","P3":"KL_mbbs_lrank_p3_final2.pdf"}
def txt(f): return subprocess.run(["pdftotext","-layout",D+f,"-"],capture_output=True,text=True).stdout
def get(st,rnd): return httpx.get(B,params={"state":st,"round":rnd},timeout=30).json()
def kl_table(t):
    out={}; cols=None; sec="MBBS"
    for ln in t.splitlines():
        s=ln.strip()
        if s in("MBBS","BDS"): sec=s
        if re.search(r"Type\s+SM",ln): cols=ln.split("Type")[1].split("Other")[0].split(); continue
        m=re.match(r"^\s*([A-Z]{2,4})\s+.*?\s([GSNM])\s+((?:[\d-]+\s+){12}[\d-]+)",ln)
        if m and cols: 
            for c,v in zip(cols,m.group(3).split()): out[(sec,m.group(1),m.group(2),c)]=v
    return out
def br_check(rnd,n=5,seed=126):
    d=get("BR",rnd); t=re.sub(r"[ \t]+"," ",txt(BRF[rnd])); names=d["colleges"]; res=[]
    for r in random.Random(seed).sample(d["rows"],n):
        name=names[r[0]]["official"] if isinstance(names.get(r[0]),dict) else r[0]
        cat,seat=r[3].split(" · ")
        pat=rf"{re.escape(re.sub(' +',' ',name))} M\.B\.B\.S\.|B\.D\.S\." 
        ok=any(ln.startswith(re.sub(" +"," ",name)) and re.search(rf"\b{seat.title()} {re.escape(cat)} {r[6]} {r[5]}\b",ln) for ln in t.splitlines())
        res.append((ok,name,r))
    return res
def kl_check(rnd,n=5,seed=126):
    d=get("KL",rnd); tab=kl_table(txt(KLF[rnd])); res=[]
    for r in random.Random(seed).sample(d["rows"],n):
        q={"Government":"G","Self-financing":"S"}.get(r[2],r[2][0])
        res.append((tab.get((r[1],r[0],q,r[3]))==str(r[5]),tab.get((r[1],r[0],q,r[3])),r))
    return res
if __name__=="__main__":
    for k in BRF: print("BR",k,br_check(k))
    for k in KLF: print("KL",k,kl_check(k))

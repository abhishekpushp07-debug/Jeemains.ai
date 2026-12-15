"""Small shared helpers for the state readers."""


def plumb(pl, i, fn):
    """fn(page) on pdfplumber page i, then free the page's cached objects: a 600-page list read in full otherwise keeps
    every page's layout in memory, and several readers at once outgrow the server's 8 GB."""
    p = pl.pages[i]
    try:
        return fn(p)
    finally:
        p.close()


def mu_find(page):
    """PyMuPDF's Table objects of a page from its ruled lines alone; its layout model's only where the page has no
    ruled table. The model can take a ruled table for a text block and rebuild it from words, joining columns (AP 2025
    MQ MBBS Special Stray, 10 ruled columns read as 5) or adding one (AP 2026 MQ BDS R2 page 8, 11 for 10)."""
    return page.find_tables(use_layout=False).tables or page.find_tables().tables


def again_stored(d, out, summary, read_both, save, agree=lambda a, b: a == b):
    """Read again, from the copy kept in object storage (same fingerprint), every list in summary that was read before.
    The rows must come out exactly as before, with each row's page added; else the list is left as it was.
    read_both(doc) -> (read A's rows, read B's rows); save(summary) after every list, so a stopped run loses nothing."""
    import gzip
    import json

    import pymupdf
    from docs import local
    for s in summary:
        path = out / f"{s['doc']}.jsonl.gz"
        kept = d.wc_college_docs.find_one({"_id": s["doc"]})
        if not path.exists() or not kept:
            continue
        before = [json.loads(x) for x in gzip.open(path, "rt")]
        a, b = read_both(pymupdf.open(local(kept)))
        if [{k: v for k, v in r.items() if k != "page"} for r in a] != before:
            print(s["doc"], "NOT THE SAME ROWS AS BEFORE: left as it was", flush=True)
            continue
        with gzip.open(path, "wt") as f:
            for r in a:
                f.write(json.dumps(r) + "\n")
        s.update(rows_b=len(b), reads_agree=agree(a, b) and len(a) > 0)
        save(summary)
        print(s["doc"], len(a), "rows", "agree" if s["reads_agree"] else f"DIFFER (b {len(b)})", flush=True)


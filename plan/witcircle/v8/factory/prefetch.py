"""Fetch every pilot page once (2 s apart) into the source folder, so the pipeline never asks the site again."""
import warnings
from pathlib import Path

import common as C
import read_examside as X

warnings.filterwarnings("ignore")
F = C.PILOT_SRC / "examside"
for ch in C.PILOT:
    subj, slug = ch["examside"]
    pdf = X.fetch(X.PDF.format(subject=subj, chapter=slug), F, binary=True)
    urls = X.chapter_urls(subj, slug, F)
    for i, u in enumerate(urls):
        X.fetch(u, F)
    print(slug, "pdf", len(pdf or b""), "pages", len(urls), flush=True)
print("DONE")

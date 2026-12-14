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


"""Phase 51 (pocket e): read one official fee document (PDF page by page, or HTML) and print the lines that carry fee
amounts, so a fee row can be quoted verbatim. Respects robots.txt (net.fetch); never bypasses a refusal.
    python /app/memory/product/phase51/proof/feegrep.py URL [regex]
"""
import re
import subprocess
import sys
import tempfile

sys.path.insert(0, "/app/backend")
from features.colleges.research import net  # noqa: E402


def text_of(url: str) -> str:
    body, meta = net.fetch(url)
    if body[:4] == b"%PDF":
        with tempfile.NamedTemporaryFile(suffix=".pdf") as f:
            f.write(body)
            f.flush()
            info = subprocess.run(["pdfinfo", f.name], capture_output=True, timeout=60).stdout.decode("utf-8", "ignore")
            pages = int(re.search(r"Pages:\s+(\d+)", info).group(1)) if re.search(r"Pages:\s+(\d+)", info) else 60
            out = []
            for p in range(1, min(pages, 320) + 1):  # page by page: small memory
                r = subprocess.run(["nice", "pdftotext", "-layout", "-f", str(p), "-l", str(p), f.name, "-"], capture_output=True, timeout=60)
                out.append(r.stdout.decode("utf-8", "ignore"))
            return "\n".join(out)
    html = body.decode("utf-8", "ignore")
    html = re.sub(r"(?is)<(script|style).*?</\1>", " ", html)
    return re.sub(r"[ \t]+", " ", re.sub(r"<[^>]+>", "\n", html))


if __name__ == "__main__":
    t = text_of(sys.argv[1])
    rx = re.compile(sys.argv[2] if len(sys.argv) > 2 else r"(?i)(tuition|hostel|mess|caution|admission fee|registration|one.?time|per annum|per year|total).{0,80}\d")
    for line in t.splitlines():
        if rx.search(line):
            print(re.sub(r"\s{2,}", "  ", line.strip())[:200])

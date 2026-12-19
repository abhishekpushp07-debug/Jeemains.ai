"""NCERT PDF -> text, memory-safe. pypdf on some figure-heavy NCERT Biology pages grows past 4 GB (the container limit is 8 GB, with
five lanes running: every lane restart then re-hit it -> a container restart loop). The text is extracted ONCE per PDF in a child
process capped at 2.5 GB, then cached on disk; if pypdf still runs out of memory, poppler's pdftotext (lean) is used instead."""
import hashlib
import os
import resource
import subprocess
import sys

DIR = "/app/backend/.runlogs/ncert_text"
CAP = 2_500_000_000


def _limit():
    resource.setrlimit(resource.RLIMIT_AS, (CAP, CAP))


def text(raw: bytes) -> str:
    key = hashlib.sha1(raw).hexdigest()[:16]
    fp = f"{DIR}/{key}.txt"
    if os.path.exists(fp):
        return open(fp, encoding="utf-8").read()
    os.makedirs(DIR, exist_ok=True)
    pdf = f"{DIR}/{key}.pdf"
    open(pdf, "wb").write(raw)
    p = subprocess.run([sys.executable, "-m", "features.witcards.engine.pdftext", pdf], cwd="/app/backend", capture_output=True,
                       preexec_fn=_limit, timeout=600)
    if p.returncode == 0:
        out = p.stdout.decode("utf-8")
    else:  # pypdf ran out of memory on this PDF: poppler, page breaks kept as newlines
        print("PDFTEXT pypdf failed -> pdftotext", key, p.stderr.decode(errors="ignore").strip().splitlines()[-1:], flush=True)
        out = subprocess.run(["pdftotext", "-enc", "UTF-8", pdf, "-"], capture_output=True, preexec_fn=_limit, timeout=600,
                             check=True).stdout.decode("utf-8").replace("\f", "\n")
    open(fp, "w", encoding="utf-8").write(out)
    os.remove(pdf)
    return out


def _child(pdf: str):
    import dataclasses
    import io

    from pypdf import PdfReader
    from pypdf._configuration import CURRENT_CONFIGURATION, get_configuration
    CURRENT_CONFIGURATION.set(dataclasses.replace(get_configuration(), stream_parsing_work_maximum_count=400_000_000, zlib_maximum_output_length=300_000_000,
                                                  zlib_maximum_recovery_input_length=60_000_000, maximum_declared_stream_length=300_000_000,
                                                  stream_decoding_work_maximum_length=2_000_000_000))
    sys.stdout.buffer.write("\n".join(p.extract_text() or "" for p in PdfReader(io.BytesIO(open(pdf, "rb").read())).pages).encode("utf-8"))


if __name__ == "__main__":
    _child(sys.argv[1])

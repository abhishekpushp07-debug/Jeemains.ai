"""OCR a scanned PDF into page texts (development only; rapidocr). Lines grouped by height. Usage: ocr_pdf.py in.pdf out.txt [dpi]"""
import sys
import numpy as np
import pymupdf
from rapidocr_onnxruntime import RapidOCR


def pages(path: str, dpi: int = 170) -> list:
    ocr, out = RapidOCR(), []
    for page in pymupdf.open(path):
        pix = page.get_pixmap(dpi=dpi)
        img = np.frombuffer(pix.samples, dtype=np.uint8).reshape(pix.h, pix.w, pix.n)[:, :, :3]
        res, _ = ocr(img)
        rows = {}
        for box, text, _conf in res or []:
            rows.setdefault(round((box[0][1] + box[2][1]) / 2 / (dpi / 12)), []).append((box[0][0], text))
        out.append("\n".join(" | ".join(t for _, t in sorted(v)) for _, v in sorted(rows.items())))
    return out


if __name__ == "__main__":
    got = pages(sys.argv[1], int(sys.argv[3]) if len(sys.argv) > 3 else 170)
    open(sys.argv[2], "w").write("\n".join(f"--- page {i + 1}\n{t}" for i, t in enumerate(got)))
    print("pages", len(got))

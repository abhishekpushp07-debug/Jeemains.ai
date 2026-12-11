"""The owner's Witcircle logo (11 Dec 2026, IMG-20261211-WA0008.jpg) made ready for the app, read only on the original.

    python3 plan/witcircle/part7/logo/make_logo.py

The picture is a plum rounded square (gold "W", white "it") and the words "Circle / JEE and NEET" on white. Here:
  - the white around it goes (only the white joined to the edges: the white "it" inside the square stays);
  - the square's soft shadow and every letter's edge are un-mixed from that white, so they sit on any canvas;
  - nothing inside the square is touched.
Made (all PNG, kept here; the app's copies are written by --app):
  witcircle-logo.png     the whole lockup, trimmed, 3x for a 56 pt high header (BrandMark while "brand" is on)
  witcircle-square.png   the square alone, trimmed, transparent around its rounded corners
  icon-1024.png          the store icon: the square's plum full bleed, the "Wit" centred (iOS rounds it itself)
  adaptive-1024.png      Android's adaptive foreground: "Wit" inside the 66 % safe circle on transparent
  splash-1284.png        the splash picture: the square on transparent, for a plum splash background"""
import sys
from pathlib import Path

import numpy as np
from PIL import Image
from scipy import ndimage

HERE = Path(__file__).resolve().parent
SRC = HERE / "owner_logo.jpg"
APP = Path("/app/frontend/assets/images")


def colour_to_alpha(rgb: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """Un-mix each pixel from white: the least alpha that explains it as some colour over white."""
    a = (255.0 - rgb).max(axis=2) / 255.0
    safe = np.maximum(a, 1e-6)[..., None]
    fg = 255.0 - (255.0 - rgb) / safe
    return np.clip(fg, 0, 255), a


def main():
    im = np.asarray(Image.open(SRC).convert("RGB")).astype(np.float64)
    h, w, _ = im.shape
    whiteish = im.min(axis=2) >= 238
    # The white joined to the picture's edges is background; white enclosed by the square (the "it") is not.
    lab, _ = ndimage.label(whiteish)
    edge = set(np.unique(np.concatenate([lab[0], lab[-1], lab[:, 0], lab[:, -1]]))) - {0}
    bg = np.isin(lab, list(edge))
    # The square: the biggest solid part, holes filled (so the "it" and the "W" belong to it).
    solid = ~whiteish & (im.max(axis=2) - im.min(axis=2) > 25) | (im.max(axis=2) < 150)
    parts, n = ndimage.label(ndimage.binary_opening(solid, iterations=2))
    sizes = ndimage.sum(np.ones_like(parts), parts, range(1, n + 1))
    square = ndimage.binary_fill_holes(parts == (int(np.argmax(sizes)) + 1))
    square = ndimage.binary_erosion(square, iterations=3)  # its own anti-aliased rim is un-mixed below
    fg, a = colour_to_alpha(im)
    keep = square
    rgb = np.where(keep[..., None], im, fg)
    alpha = np.where(keep, 1.0, np.where(bg & (a < 0.03), 0.0, a))
    # Inside each letter (not near white at all) stays fully solid: un-mixing only matters at edges and in the shadow.
    near_bg = ndimage.binary_dilation(bg, iterations=3)
    shadow = ndimage.binary_dilation(square, iterations=60) & ~square
    solid_letters = ~near_bg & ~shadow & ~keep & (a > 0.35)
    rgb = np.where(solid_letters[..., None], im, rgb)
    alpha = np.where(solid_letters, 1.0, alpha)
    rgba = np.dstack([rgb, alpha * 255]).round().astype(np.uint8)
    out = Image.fromarray(rgba, "RGBA")

    def trim(img: Image.Image, pad: int) -> Image.Image:
        box = img.getchannel("A").point(lambda v: 255 if v > 8 else 0).getbbox()
        l, t, r, b = box
        return img.crop((max(0, l - pad), max(0, t - pad), min(img.width, r + pad), min(img.height, b + pad)))

    lockup = trim(out, 6)
    lockup_h = 168  # 3x of a 56 pt header
    lockup.resize((round(lockup.width * lockup_h / lockup.height), lockup_h), Image.LANCZOS).save(HERE / "witcircle-logo.png", optimize=True)

    ys, xs = np.nonzero(square)
    sq_box = (xs.min() - 8, ys.min() - 8, xs.max() + 9, ys.max() + 9)
    sq = out.crop(sq_box)
    sq.resize((512, round(512 * sq.height / sq.width)), Image.LANCZOS).save(HERE / "witcircle-square.png", optimize=True)

    # The plum to fill to the edges: the square's own colour just inside its border, all round.
    inner = ndimage.binary_erosion(square, iterations=40) & ~ndimage.binary_erosion(square, iterations=48)
    plum = tuple(int(v) for v in np.median(im[inner], axis=0))
    # The letters alone ("W", "it" and the sparkles): gold and white stand far above the plum in green, the plum (gloss
    # included) never does. Taken from well inside the square, away from its bevel; un-mixed from the plum behind.
    core_area = ndimage.binary_erosion(square, iterations=22)
    g = im[..., 1]
    raw = np.clip((g - 75.0) / 70.0, 0, 1) * core_area
    # Only the letters' own shapes: the biggest parts are the "W", the "t" and the "i"; everything whose middle lies in
    # their box (the i's dot, the sparkles) belongs too; the square's gloss and bevel, outside that box, do not.
    lab2, n2 = ndimage.label(raw > 0.5)
    areas = ndimage.sum(np.ones_like(lab2), lab2, range(1, n2 + 1))
    big3 = np.argsort(areas)[::-1][:3] + 1
    ys3, xs3 = np.nonzero(np.isin(lab2, big3))
    pad = round(0.025 * h)
    y0, y1, x0, x1 = ys3.min() - pad, ys3.max() + pad, xs3.min() - pad, xs3.max() + pad
    centres = ndimage.center_of_mass(np.ones_like(lab2), lab2, range(1, n2 + 1))
    near_big = ndimage.binary_dilation(np.isin(lab2, big3), iterations=15)
    touching = set(np.unique(lab2[near_big])) - {0}
    kept_parts = [i + 1 for i, (cy, cx) in enumerate(centres) if y0 <= cy <= y1 and x0 <= cx <= x1
                  and (areas[i] >= 0.02 * areas.max() or (i + 1) in touching)]  # a loose speck of gloss is not a letter
    own = ndimage.binary_dilation(np.isin(lab2, kept_parts), iterations=3)
    la = raw * own
    back = np.array(plum, dtype=np.float64)
    letters_rgb = np.clip((im - (1 - la[..., None]) * back) / np.maximum(la, 1e-6)[..., None], 0, 255)
    letters = Image.fromarray(np.dstack([letters_rgb, la * 255]).round().astype(np.uint8), "RGBA")
    letters = letters.crop(letters.getchannel("A").point(lambda v: 255 if v > 20 else 0).getbbox())
    # The plum's own light: lighter at the top, deeper at the bottom (sampled clear of the letters).
    clear = ndimage.binary_erosion(square, iterations=70) & (raw < 0.02)
    rows = np.nonzero(clear.any(axis=1))[0]
    band = max(8, (rows[-1] - rows[0]) // 6)
    top = np.median(im[rows[0]:rows[0] + band][clear[rows[0]:rows[0] + band]], axis=0)
    bottom = np.median(im[rows[-1] - band:rows[-1]][clear[rows[-1] - band:rows[-1]]], axis=0)

    def plum_field(size: int) -> Image.Image:
        t = np.linspace(0, 1, size)[:, None, None]
        field = (top * (1 - t) + bottom * t) * np.ones((size, size, 3))
        return Image.fromarray(field.round().astype(np.uint8), "RGB")

    def letters_at(width_share: float, size: int) -> tuple[Image.Image, tuple[int, int]]:
        s = size * width_share / letters.width
        lt = letters.resize((round(letters.width * s), round(letters.height * s)), Image.LANCZOS)
        return lt, ((size - lt.width) // 2, (size - lt.height) // 2)

    # Store icon: plum to every edge (iOS and Android round it themselves), the letters 74 % wide.
    icon = plum_field(1024).convert("RGBA")
    lt, at = letters_at(0.74, 1024)
    icon.alpha_composite(lt, at)
    icon.convert("RGB").save(HERE / "icon-1024.png", optimize=True)
    # Android adaptive foreground: the letters inside the 66 % safe circle, on transparent (background colour: plum).
    fgnd = Image.new("RGBA", (1024, 1024), (0, 0, 0, 0))
    lt, at = letters_at(0.58, 1024)
    fgnd.alpha_composite(lt, at)
    fgnd.save(HERE / "adaptive-1024.png", optimize=True)
    print("plum top", "#%02X%02X%02X" % tuple(int(v) for v in top), "bottom", "#%02X%02X%02X" % tuple(int(v) for v in bottom))
    splash = Image.new("RGBA", (1284, 1284), (0, 0, 0, 0))
    s = sq.resize((720, round(720 * sq.height / sq.width)), Image.LANCZOS)
    splash.paste(s, ((1284 - s.width) // 2, (1284 - s.height) // 2), s)
    splash.save(HERE / "splash-1284.png", optimize=True)
    print("plum", "#%02X%02X%02X" % plum, "lockup", lockup.size, "->", Image.open(HERE / "witcircle-logo.png").size, "square", sq.size)
    if "--app" in sys.argv:
        for name in ("witcircle-logo.png", "witcircle-square.png"):
            (APP / name).write_bytes((HERE / name).read_bytes())
        print("copied to", APP)


if __name__ == "__main__":
    main()

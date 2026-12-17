"""Phase 62 (root, iteration 88): Units figures rebuilt from each card's OWN numbers ($0-AI; only the vision judge spends).
    cd /app/backend && python -m features.witcards.engine.fix88units"""
from . import fix62units as U

SF = lambda v, t=None: {"family": "sigfig", "value": v, **({"title": t} if t else {})}
RD = lambda v, k: {"family": "rounding", "value": v, "keep": k}
D = lambda terms, note=None: {"family": "dims", "terms": terms, **({"note": note} if note else {})}
SPECS = {
    "015": SF("287.5"), "016": SF("2.308", "2.308 s is more precise than 2.3 s"), "017": {"family": "vernier", "reading_mm": 24.5},
    "018": SF("0.02308", "2.308 cm = 0.02308 m: still 4 significant figures"), "019": SF("15.38"), "020": SF("40.07"), "021": SF("0.00052"),
    "023": SF("4500"), "028": SF("1.28 × 10^7"), "029": SF("2.080 × 10^-2"), "041": SF("4.700 × 10^3", "4.700 m = 4.700 × 10³ mm"),
    "030": {"family": "magnitude", "a": 1.28, "b": 7}, "031": {"family": "magnitude", "a": 3, "b": 8}, "032": {"family": "magnitude", "a": 7.2, "b": 9},
    "033": RD("19.6035", 1), "034": RD("7.85398", 2), "035": RD("1.68804", 2), "039": RD("0.1044", 3),
    "047": D([{"name": "v²", "L": 2, "T": -2}, {"name": "u", "L": 1, "T": -1}]),
    "054": D([{"name": "u t", "L": 1}, {"name": "a t²", "L": 1}], "both terms are L: dimensions cannot fix the ½"),
    "063": D([{"name": "K", "M": 1, "L": 2, "T": -2}, {"name": "½ m v²", "M": 1, "L": 2, "T": -2}]),
}

if __name__ == "__main__":
    U.main(SPECS=SPECS, redo_all=True, cap=0.08)

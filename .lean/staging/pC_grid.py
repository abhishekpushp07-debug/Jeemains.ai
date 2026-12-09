# Pocket C (9 Dec 2026, the owner: "questions should fit, options clear; forcing a fit would look bad"):
# during a test, options that keep their size in half the width sit two to a row (A B / C D). Nothing is ever drawn
# smaller; long options stay one under another as before. Review screens are untouched.
# Applies only if every old line is found exactly once; otherwise changes nothing.
import sys
F = "/app/frontend/"
edits = {
    F + "src/assets/pieces.ts": [
        ("""/** Scale of the question pictures and of the option pictures in a column `width` wide.""",
         """/** Options two to a row during a test (the owner, 9 Dec 2026), only when every option keeps the size `option` it has
 *  in the one-column list: "beside" = letter, picture and tick in a row in half the width; "stack" = the letter and
 *  the tick above a picture that takes the half; null = one under another as before (options typed as maths too, whose
 *  width is not known before they are drawn). */
export function optionGrid(pieces: Piece[], typed: Record<string, string> | null | undefined, keys: string[], width: number, option: number): "beside" | "stack" | null {
  if (keys.length < 2 || keys.some(k => typed?.[k])) return null;
  const widest = Math.max(...keys.map(k => pieces.find(p => p.part === k)?.w ?? Infinity));
  const cell = (width - FRAME.gap) / 2;
  if (widest * option <= cell - OPTION_FRAME) return "beside";
  if (widest * option <= cell - PAPER_FRAME) return "stack";
  return null;
}

/** Scale of the question pictures and of the option pictures in a column `width` wide."""),
    ],
    F + "src/components/Pieces.tsx": [
        ("""import { FRAME, PIECE_ZOOM, pieceLayout, piecesOf } from "@/src/assets/pieces";""",
         """import { FRAME, PIECE_ZOOM, optionGrid, pieceLayout, piecesOf } from "@/src/assets/pieces";"""),
        ("""  const paths = useMemo(() => imagePaths(id, q, "piece", version), [id, q, version]);""",
         """  const paths = useMemo(() => imagePaths(id, q, "piece", version), [id, q, version]);
  const keys = Object.keys(q.options || {});
  // During a test, options that keep their size in half the width go two to a row; review screens keep one column.
  const grid = review ? null : optionGrid(pieces, q.typed_options, keys, column, scale.option);
  const stacked = grid ? grid === "stack" : scale.stack;
  const arrange = (cards: React.ReactNode[]) => !grid ? cards : Array.from({ length: Math.ceil(cards.length / 2) }, (_, r) => (
    <View key={r} testID={`${testPrefix}-option-row-${r}`} style={styles.row}>
      {cards.slice(r * 2, r * 2 + 2)}{r * 2 + 1 >= cards.length ? <View style={styles.cell} /> : null}
    </View>
  ));"""),
        ("""          {Object.keys(q.options || {}).map(key => {""",
         """          {arrange(keys.map(key => {"""),
        ("""              <View testID={`${testPrefix}-option-paper-${key}`} style={[styles.paper, scale.stack ? styles.paperStack : styles.paperBeside]}>""",
         """              <View testID={`${testPrefix}-option-paper-${key}`} style={[styles.paper, stacked ? styles.paperStack : styles.paperBeside]}>"""),
        ("""accessibilityState={{ selected: on }} style={[styles.card, scale.stack && styles.cardStack, on && styles.cardOn]}>
                {scale.stack ? <><View style={styles.head}>{chip}{tick}</View>{paper}</> : <>{chip}{paper}{tick}</>}""",
         """accessibilityState={{ selected: on }} style={[styles.card, stacked && styles.cardStack, grid && styles.cell, on && styles.cardOn]}>
                {stacked ? <><View style={styles.head}>{chip}{tick}</View>{paper}</> : <>{chip}{paper}{tick}</>}"""),
        ("""            );
          })}
        </View>
      </>}""",
         """            );
          }))}
        </View>
      </>}"""),
        ("""  optionsReview: { gap: 18, marginTop: 6 },""",
         """  optionsReview: { gap: 18, marginTop: 6 },
  row: { flexDirection: "row", gap: FRAME.gap }, // two options a row: both cards as tall as the taller one
  cell: { flex: 1, minWidth: 0 },"""),
    ],
}
texts = {p: open(p).read() for p in edits}
bad = [(p, o[:70]) for p, es in edits.items() for o, _ in es if texts[p].count(o) != 1]
if bad:
    print("NOT APPLIED, not found exactly once:", bad); sys.exit(1)
for p, es in edits.items():
    s = texts[p]
    for o, n in es:
        s = s.replace(o, n)
    open(p, "w").write(s)
print("applied", len(edits), "files")

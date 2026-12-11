# D. Every place a class is already used (10 Dec 2026)

Lines of code that use a class (11, 12, dropper), a class list, a target or exam year. App and server. Read from the code with one pattern (`classLevel`, `class_level`, `Class 11/12`, `11th/12th`, `dropper`, `targetYear`, `exam_year`, ...).

### `app/catalogue.tsx` (13)

- L17: `import { ClassLevel, hasClasses, rowClass, useClassBook } from "@/src/classLevel";`
- L21: `// Chapter-wise, for a subject that is split into classes: All (Class 11 first, then Class 12), or one class alone.`
- L23: `// Glossy tabs like My Tests', each in its own colour: All baby pink, Class 11 yellow, Class 12 sky blue.`
- L24: `const CLASS_TABS: { key: ClassTab; label: string; look: TabLook }[] = [`
- L26: `{ key: "11", label: "Class 11", look: { on: [colors.custom_tabSun, colors.custom_tabSunDeep], rest: [colors.custom_tabSunSoft, colors.custom_tabSunSoftDeep], edge: tabEdges.sun, gl`
- L27: `{ key: "12", label: "Class 12", look: { on: [colors.custom_tabSky, colors.custom_tabSkyDeep], rest: [colors.custom_tabSkySoft, colors.custom_tabSkySoftDeep], edge: tabEdges.sky, gl`
- L143: `// grouped here: Class 11, then Class 12. Every other list is read a page at a time, exactly as before.`
- L155: `// Each chapter's class (the website's own class_level first, else the app's list), and the rows of the tab in view.`
- L160: `const part = (level: ClassLevel / null) => items.filter((_, i) => levels[i] === level);`
- L163: `const rows = cls === "11" ? c11 : cls === "12" ? c12 : [...under("head-11", "Class 11", c11), ...under("head-12", "Class 12", c12), ...under("head-other", "Other", rest)];`
- L200: `<View testID="catalogue-class-tabs" style={styles.classTabs}>`
- L202: `` items={CLASS_TABS.map((t) => ({ ...t, sub: view.grouped ? String(view.n[t.key]) : undefined, subTestID: `catalogue-class-${t.key}-count` }))} /> ``
- L250: `classTabs: { paddingHorizontal: space.lg, marginTop: space.md },`

### `src/analysis/SolutionInsight.tsx` (1)

- L17: `` if (c) facts.push(["class", `${pc(c.correct)} ne sahi kiya`]); ``

### `src/api/examCatalog.ts` (3)

- L5: `import { hasClasses } from "@/src/classLevel";`
- L55: `/** One list whole, for a screen that regroups it on the phone (Class 11 / Class 12). Asked for with per_page=100: a`
- L58: `*  student sees the same list, grouped by the app's own Class 11 / Class 12 list (src/classLevel.ts). */`

### `src/classLevel.ts` (19)

- L1: `// Which class a chapter belongs to: Class 11 or Class 12.`
- L2: `// The list (exam -> subject -> chapter name -> 11 or 12) comes with the app (classLevels.json), so a screen groups its`
- L3: `// chapters without waiting for anything. Our server keeps the same list (backend/class_levels.json) and says its number`
- L6: `` // A chapter is looked up by its name written plainly (`classKey`), so "01 Units, Dimensions and Errors" (the website's ``
- L8: `// class: screens show it after the others, never hide it.`
- L9: `` // The Chapter-wise list also reads the website's own `class_level` on each row (`rowClass`): when the website says 11 ``
- L12: `// names in it) once the website sends class_level for its rows.`
- L15: `import builtIn from "./classLevels.json";`
- L17: `export type ClassLevel = 11 / 12;`
- L24: `` *  The server's `key` (backend/class_levels.py) does the same. */ ``
- L25: `export const classKey = (title: string) => String(title).toLowerCase().replace(/^\s*\d+[.)]?\s+/, "").replace(/&/g, " and ").replace(/[^a-z0-9]+/g, " ").trim();`
- L28: `export function classOf(exam: string, subject: string, title: string): ClassLevel / null {`
- L29: `const level = book.exams[exam]?.[subject]?.[classKey(title)];`
- L32: `` /** A chapter-wise row of the website: its own `class_level` (11 or 12, as a number or as text such as "12" or ``
- L33: `*  "Class 12") comes first; when it is missing, empty or anything else, the app's list above decides, as before.`
- L35: `export function rowClass(exam: string, subject: string, row: { title?: unknown; class_level?: unknown }): ClassLevel / null {`
- L36: `const given = Number(String(row.class_level ?? "").replace(/^\s*class\s*/i, ""));`
- L37: `return given === 11 // given === 12 ? given : classOf(exam, subject, String(row.title // ""));`
- L55: `/** For a screen that groups by class: it is drawn again if a newer list arrives. Gives the list's version. */`

### `src/rapid/ScopeSheet.tsx` (5)

- L11: `import { classOf, useClassBook } from "@/src/classLevel";`
- L21: `const CLASS_EXAM = "jee-main";`
- L42: `* for Physics, Chemistry and Maths the Class 11 chapters first, then the Class 12 ones, each under a small heading.`
- L61: `const all = shown.flatMap(chapters), levels = all.map((c) => classOf(CLASS_EXAM, c.subject, c.name));`
- L64: `// Physics, Chemistry, Maths: Class 11 first, then Class 12; a chapter whose class is not known comes last. Only the order`

### `backend/app_switches.py` (3)

- L6: `import class_levels`
- L64: `# "classes": the number of the Class 11 / Class 12 chapter list (class_levels.py). An app that carries an older list`
- L68: `return {"pictures": PICTURES_STEP, "matched": await matched.card_on(db, MATCHED_CARD), "classes": class_levels.VERSION, "keep": KEEP_RESULTS,`

### `backend/class_levels.py` (7)

- L1: `"""Which class a chapter belongs to: Class 11 or Class 12 (GET /api/app/classes).`
- L3: `The list is class_levels.json beside this file: exam -> subject -> chapter name -> 11 or 12. A chapter is looked up by`
- L6: `("Units & Measurements"). A chapter that is not in the list has no class: the app shows it after the others and never`
- L9: `The app carries the same list (frontend/src/classLevels.json; backend/tests/test_class_levels.py keeps the two`
- L11: `exam, without a new app build: change class_levels.json here, raise its "version" by one and publish. GET`
- L20: `with open(os.path.join(os.path.dirname(__file__), "class_levels.json"), encoding="utf-8") as _file:`
- L30: `` """A chapter's name as the list knows it. The app's `classKey` (frontend/src/classLevel.ts) does the same.""" ``

### `backend/partner_share.py` (2)

- L82: `level = user.get("class_level") if user.get("class_level") is not None else user.get("class")`
- L84: `"class": str(level) if level is not None else None}`

### `backend/rank_predictor.py` (2)

- L389: `res["delhi_note"] = "Delhi region cutoff ke liye 11th-12th Delhi ke school se hona zaroori hai."`
- L475: `return "Delhi region seat sirf Delhi se 12th pass students ke liye hai"`

### `backend/server.py` (2)

- L32: `import class_levels`
- L144: `api.include_router(class_levels.router)`

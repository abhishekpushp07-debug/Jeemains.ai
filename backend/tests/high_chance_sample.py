"""High chance questions for the OWNER'S EYES ON THE PREVIEW ONLY, until jeelive.ai has its own doors.

    python3 backend/tests/high_chance_sample.py show    # writes made-up questions and switches the look on
    python3 backend/tests/high_chance_sample.py hide    # switches the look off (the questions stay, unseen; nothing is deleted)

With the look on, the JEE Main page shows "High chance questions" open, marked PREVIEW, with a small PREVIEW switch that
shows the page both ways (open, and "Jald aa raha hai"). The subject pages list these made-up questions. "Mock banao"
still asks jeelive.ai, which makes no such paper yet: the app says so and makes nothing. The look is read only by the
workspace's own server (workspace.py), whatever the database holds; this script writes only into a workspace database.
After show / hide, restart the app's server (sudo supervisorctl restart backend) or wait two to four minutes."""
import sys
import time
from pathlib import Path

from dotenv import dotenv_values
from pymongo import MongoClient, UpdateOne

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import workspace
from high_chance import LOOK_META

ROWS = {
    "Physics": [("Kinematics", "A ball is thrown vertically up with speed $u$. The time it takes to come back to the thrower's hand is"),
                ("Laws of Motion", "A block of mass $m$ rests on a rough incline of angle $\\theta$. The least coefficient of friction for it to stay at rest is"),
                ("Current Electricity", "Two resistors $R_1$ and $R_2$ are joined in parallel across a cell. The ratio of the heat produced in them is"),
                ("Circular Motion", "A particle moves in a circle of radius $r$ with constant speed $v$. Its acceleration is"),
                ("Units and Dimensions", "The dimensional formula of Planck's constant is"),
                ("Ray Optics", "A convex lens of focal length $f$ forms a real image twice the size of the object. The object distance is"),
                ("Gravitation", "The escape speed from the surface of a planet of mass $M$ and radius $R$ is"),
                ("Mechanical Properties of Solids", "A wire of length $L$ is stretched by a load. The energy stored per unit volume is"),
                ("Electrostatics", "Two point charges $q$ and $-q$ are a distance $d$ apart. The electric field midway between them is"),
                ("Thermodynamics", "In an adiabatic expansion of an ideal gas, the work done by the gas equals"),
                ("Modern Physics", "The de Broglie wavelength of an electron accelerated through a potential $V$ is proportional to"),
                ("Waves", "A string fixed at both ends vibrates in its third harmonic. The number of nodes, ends included, is")],
    "Chemistry": [("Chemical Bonding", "The hybridisation of the central atom in $\\mathrm{SF_4}$ is"),
                  ("Redox Reactions", "The number of moles of $\\mathrm{KMnO_4}$ reduced by one mole of $\\mathrm{KI}$ in alkaline medium is"),
                  ("Periodic Table", "Which of these has the highest first ionisation enthalpy?"),
                  ("Ionic Equilibrium", "The pH of a $10^{-3}$ M solution of $\\mathrm{HCl}$ is"),
                  ("Nomenclature", "The IUPAC name of $\\mathrm{CH_3CH(OH)CH_3}$ is"),
                  ("Chemical Kinetics", "For a first order reaction the half-life is 20 min. The rate constant is"),
                  ("Coordination Compounds", "The number of geometrical isomers of $\\mathrm{[Pt(NH_3)_2Cl_2]}$ is"),
                  ("Thermodynamics", "For a spontaneous process at constant temperature and pressure, the change in Gibbs energy is"),
                  ("Electrochemistry", "The standard cell potential of a cell is $1.10$ V. For $n = 2$, $\\Delta G^\\circ$ in kJ is"),
                  ("p-Block Elements", "The oxidation state of sulphur in $\\mathrm{H_2S_2O_8}$ is"),
                  ("Hydrocarbons", "The major product of the addition of $\\mathrm{HBr}$ to propene is"),
                  ("Biomolecules", "The sugar present in DNA is")],
    "Mathematics": [("Quadratic Equations", "If the roots of $x^2 - 5x + k = 0$ differ by 1, then $k$ is"),
                    ("Limits", "The value of $\\lim_{x \\to 0} \\frac{\\sin 3x}{x}$ is"),
                    ("Definite Integration", "The value of $\\int_0^{\\pi/2} \\sin^2 x \\, dx$ is"),
                    ("Matrices", "If $A$ is a $3 \\times 3$ matrix with $|A| = 4$, then $|2A|$ is"),
                    ("Binomial Theorem", "The coefficient of $x^3$ in $(1 + x)^6$ is"),
                    ("Straight Lines", "The distance of the point $(1, 2)$ from the line $3x + 4y = 1$ is"),
                    ("Probability", "Two dice are thrown. The probability that the sum is 7 is"),
                    ("Vectors", "If $|\\vec a| = 2$, $|\\vec b| = 3$ and $\\vec a \\cdot \\vec b = 3$, the angle between them is"),
                    ("Complex Numbers", "The modulus of $\\frac{1 + i}{1 - i}$ is"),
                    ("Sequences and Series", "The sum of the first 20 terms of the A.P. $3, 7, 11, \\ldots$ is"),
                    ("Differential Equations", "The order of the differential equation $\\frac{d^2y}{dx^2} + \\left(\\frac{dy}{dx}\\right)^3 = 0$ is"),
                    ("Conic Sections", "The eccentricity of the ellipse $\\frac{x^2}{25} + \\frac{y^2}{16} = 1$ is")],
}


def main(what):
    if what not in ("show", "hide"):
        sys.exit(__doc__)
    env = dotenv_values(Path(__file__).resolve().parents[1] / ".env")
    if not workspace.own(env["MONGO_URL"]):  # never written into a database that is not the workspace's own
        sys.exit("This database is not the workspace's own: the look is for the preview only. Nothing was written.")
    db = MongoClient(env["MONGO_URL"])[env["DB_NAME"]]
    if what == "show":
        ops = [UpdateOne({"_id": f"hc-sample-{s[:4].lower()}-{i:02d}"}, {"$set": {"subject": s, "n": i, "chapter": chapter, "type": "integer" if i % 5 == 0 else "mcq", "text": text}}, upsert=True)
               for s, rows in ROWS.items() for i, (chapter, text) in enumerate(rows, 1)]
        db.high_chance_sample.bulk_write(ops)
    db.rf_meta.update_one({"_id": LOOK_META}, {"$set": {"value": what == "show", "ts": time.time()}}, upsert=True)
    print(what, "done - restart the app's server or wait two to four minutes")


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "")

"""MACHINE: the home exam's syllabus, read from its pack (tejas/exam_packs/<slug>.json · chapters.families). Each chapter is keyed by
subject plus name, never by name alone (NEET UG has "Biomolecules" in Chemistry and in Zoology). Class 11 / 12 per chapter, an alias
table of common print spellings, and the closest matches for an unknown name. A pack without families (JeeLive's JEE Main) gives an
empty syllabus, and every caller keeps its JEE behaviour. Data only: nothing here reads or writes the database."""
import difflib
import hashlib
import json
import re
from functools import lru_cache
from pathlib import Path

from .exam_profile import slug as home_slug

DIR = Path(__file__).with_name('exam_packs')
BULLETIN = "CHECK THE YEAR'S BULLETIN"   # the syllabus is the NMC / NTA one of the exam year (memory/neetlive/SYLLABUS_SOURCE.md)

# LOCAL (NEET UG, NCERT): Class 11 / 12 by the pack's chapter order in each subject; the two practical chapters count as Class 12.
CLASSES = {'neet-ug': {'Physics': [11] * 14 + [12] * 15,
                       'Chemistry': [11] * 7 + [12] * 6 + [11] * 3 + [12] * 5,
                       'Botany': [11] * 10 + [12] * 7,
                       'Zoology': [11] * 9 + [12] * 6}}

# LOCAL (NEET UG): common print spellings -> the pack's chapter, by subject.
ALIASES = {'neet-ug': {
    'Physics': {'Units and Measurement': 'Units and Measurements', 'Physical World and Measurement': 'Units and Measurements', 'Units and Dimensions': 'Units and Measurements',
                'Motion in One Dimension': 'Motion in a Straight Line', 'Rectilinear Motion': 'Motion in a Straight Line',
                'Motion in Two Dimensions': 'Motion in a Plane', 'Projectile Motion': 'Motion in a Plane',
                'NLM': 'Laws of Motion', "Newton's Laws of Motion": 'Laws of Motion', 'Work Energy Power': 'Work, Energy and Power', 'Work and Energy': 'Work, Energy and Power',
                'Rotational Motion': 'System of Particles and Rotational Motion', 'Rotational Mechanics': 'System of Particles and Rotational Motion', 'Gravity': 'Gravitation',
                'Elasticity': 'Mechanical Properties of Solids', 'Fluid Mechanics': 'Mechanical Properties of Fluids', 'Fluids': 'Mechanical Properties of Fluids',
                'Thermal Properties': 'Thermal Properties of Matter', 'Calorimetry': 'Thermal Properties of Matter', 'Heat and Thermodynamics': 'Thermodynamics',
                'Kinetic Theory of Gases': 'Kinetic Theory', 'KTG': 'Kinetic Theory', 'SHM': 'Oscillations', 'Simple Harmonic Motion': 'Oscillations', 'Wave Motion': 'Waves',
                'Electrostatics': 'Electric Charges and Fields', 'Electric Field': 'Electric Charges and Fields', 'Capacitance': 'Electrostatic Potential and Capacitance',
                'Electric Current': 'Current Electricity', 'Magnetic Effects of Current': 'Moving Charges and Magnetism', 'Magnetism': 'Magnetism and Matter',
                'EMI': 'Electromagnetic Induction', 'AC': 'Alternating Current', 'Alternating Currents': 'Alternating Current', 'EM Waves': 'Electromagnetic Waves',
                'Ray Optics': 'Ray Optics and Optical Instruments', 'Geometrical Optics': 'Ray Optics and Optical Instruments', 'Optical Instruments': 'Ray Optics and Optical Instruments',
                'Dual Nature': 'Dual Nature of Radiation and Matter', 'Dual Nature of Matter and Radiation': 'Dual Nature of Radiation and Matter', 'Photoelectric Effect': 'Dual Nature of Radiation and Matter',
                'Atomic Physics': 'Atoms', 'Nuclear Physics': 'Nuclei', 'Semiconductors': 'Semiconductor Electronics', 'Semiconductor Devices': 'Semiconductor Electronics',
                'Semiconductor Electronics Materials Devices and Simple Circuits': 'Semiconductor Electronics', 'Practical Physics': 'Experimental Skills'},
    'Chemistry': {'Mole Concept': 'Some Basic Concepts of Chemistry', 'Basic Concepts of Chemistry': 'Some Basic Concepts of Chemistry', 'Atomic Structure': 'Structure of Atom',
                  'Periodic Table': 'Classification of Elements and Periodicity in Properties', 'Periodic Classification': 'Classification of Elements and Periodicity in Properties',
                  'Periodicity': 'Classification of Elements and Periodicity in Properties', 'Chemical Bonding': 'Chemical Bonding and Molecular Structure',
                  'Thermodynamics': 'Chemical Thermodynamics', 'Chemical Equilibrium': 'Equilibrium', 'Ionic Equilibrium': 'Equilibrium', 'Redox': 'Redox Reactions',
                  'Solution': 'Solutions', 'Kinetics': 'Chemical Kinetics', 'p Block': 'p-Block Elements', 'The p-Block Elements': 'p-Block Elements',
                  'd and f Block': 'd- and f-Block Elements', 'd-Block and f-Block Elements': 'd- and f-Block Elements', 'The d- and f-Block Elements': 'd- and f-Block Elements',
                  'Coordination Chemistry': 'Coordination Compounds', 'GOC': 'Some Basic Principles of Organic Chemistry', 'General Organic Chemistry': 'Some Basic Principles of Organic Chemistry',
                  'Organic Chemistry Some Basic Principles and Techniques': 'Some Basic Principles of Organic Chemistry',
                  'Purification of Organic Compounds': 'Purification and Characterisation of Organic Compounds', 'Haloalkanes and Haloarenes': 'Organic Compounds Containing Halogens',
                  'Alcohols Phenols and Ethers': 'Organic Compounds Containing Oxygen', 'Aldehydes Ketones and Carboxylic Acids': 'Organic Compounds Containing Oxygen',
                  'Amines': 'Organic Compounds Containing Nitrogen', 'Practical Chemistry': 'Principles Related to Practical Chemistry'},
    'Botany': {'Cell The Unit of Life': 'Cell: The Unit of Life', 'Cell Unit of Life': 'Cell: The Unit of Life', 'Cell Biology': 'Cell: The Unit of Life',
               'Cell Cycle': 'Cell Cycle and Cell Division', 'Cell Division': 'Cell Cycle and Cell Division', 'Photosynthesis': 'Photosynthesis in Higher Plants',
               'Plant Growth': 'Plant Growth and Development', 'Sexual Reproduction in Plants': 'Sexual Reproduction in Flowering Plants',
               'Genetics': 'Principles of Inheritance and Variation', 'Principles of Inheritance': 'Principles of Inheritance and Variation',
               'Molecular Biology': 'Molecular Basis of Inheritance', 'Organisms and Population': 'Organisms and Populations', 'Biodiversity': 'Biodiversity and Conservation',
               'Morphology': 'Morphology of Flowering Plants', 'Plant Anatomy': 'Anatomy of Flowering Plants', 'Five Kingdom Classification': 'Biological Classification'},
    'Zoology': {'Structural Organization in Animals': 'Structural Organisation in Animals', 'Breathing and Respiration': 'Breathing and Exchange of Gases',
                'Body Fluids': 'Body Fluids and Circulation', 'Excretion': 'Excretory Products and their Elimination', 'Locomotion': 'Locomotion and Movement',
                'Neural Control': 'Neural Control and Coordination', 'Nervous System': 'Neural Control and Coordination', 'Endocrine System': 'Chemical Coordination and Integration',
                'Chemical Coordination': 'Chemical Coordination and Integration', 'Human Health': 'Human Health and Disease',
                'Biotechnology Principles and Processes': 'Biotechnology: Principles and Processes', 'Biotechnology Applications': 'Biotechnology and its Applications'},
}}
REMOVED = ('Transport in Plants', 'Mineral Nutrition', 'Digestion and Absorption')   # NCERT chapters out of the NEET UG syllabus


def norm(text):
    return ' '.join(re.sub(r'[^a-z0-9]+', ' ', str(text or '').replace('&', ' and ').lower()).split())


@lru_cache(maxsize=4)
def pack(slug=None):
    p = DIR / f'{slug or home_slug()}.json'
    raw = p.read_bytes() if p.exists() else b'{}'
    d = json.loads(raw)
    fams = (d.get('chapters') or {}).get('families') or [] if isinstance(d.get('chapters'), dict) else []
    return {'id': d.get('id'), 'name': d.get('name'), 'version': d.get('version'), 'sha256': hashlib.sha256(raw).hexdigest()[:16], 'subjects': d.get('subjects') or [], 'families': fams}


@lru_cache(maxsize=4)
def chapters(slug=None):
    """[{subject, number, name, class, key}] in P -> C -> B -> Z order, numbered within each subject; [] for a pack without families."""
    s = slug or home_slug()
    p, out = pack(s), []
    cls = CLASSES.get(s, {})
    for subject in p['subjects']:
        rows = [f for f in p['families'] if f['subject'] == subject]
        for i, f in enumerate(rows):
            levels = cls.get(subject) or []
            out.append({'subject': subject, 'number': i + 1, 'name': f['family'], 'class': levels[i] if i < len(levels) else None, 'key': f"{subject}|{f['family']}"})
    return tuple(out)


def listing(slug=None):
    return [dict(c) for c in chapters(slug)]


def _index(slug):
    s = slug or home_slug()
    by = {}
    for c in chapters(s):
        by.setdefault(c['subject'], {})[norm(c['name'])] = c
    for subject, table in ALIASES.get(s, {}).items():
        for alias, name in table.items():
            hit = by.get(subject, {}).get(norm(name))
            if hit:
                by[subject].setdefault(norm(alias), hit)
    return by


GROUPS = {'biology': ('Botany', 'Zoology')}   # a printed 'Biology' column: the name decides Botany or Zoology


def subjects_of(subject, slug=None):
    """The pack subjects a printed subject cell means: case / spaces ignored; 'Biology' = Botany + Zoology; () if none."""
    s = norm(subject)
    if not s:
        return ()
    own = [x for x in pack(slug)['subjects'] if norm(x) == s]
    return tuple(own) or tuple(x for x in GROUPS.get(s, ()) if x in pack(slug)['subjects'])


def where(name, slug=None):
    by, n = _index(slug), norm(name)
    return [t[n] for t in by.values() if n in t]


def resolve(name, subject=None, slug=None):
    """The chapter (dict) for a printed name in a subject (case-blind; 'Biology' = Botany or Zoology); without a subject only a name found
    in one subject. None if unknown / ambiguous."""
    by, n = _index(slug), norm(name)
    if not n:
        return None
    if subject:
        hits = [by.get(s, {}).get(n) for s in subjects_of(subject, slug)]
        hits = [h for h in hits if h]
        return hits[0] if len(hits) == 1 else None
    hits = where(name, slug)
    return hits[0] if len(hits) == 1 else None


def suggest(name, subject=None, slug=None, k=3):
    """The closest chapter names (in the subject when given) for an unknown name."""
    subs = subjects_of(subject, slug) if subject else ()
    pool = [c['name'] for c in chapters(slug) if not subs or c['subject'] in subs]
    by = {norm(x): x for x in pool}
    return [by[x] for x in difflib.get_close_matches(norm(name), list(by), n=k, cutoff=0.3)] or pool[:k]


def held_reason(name, subject=None, slug=None):
    found = where(name, slug)
    if subject and not subjects_of(subject, slug):
        return (f"Subject '{subject}' is not a {pack(slug).get('name') or 'exam'} subject ({', '.join(pack(slug)['subjects'])}). "
                f"Closest chapters: {', '.join(suggest(name, None, slug))}.")
    if len(found) > 1 and not (subject and resolve(name, subject, slug)):
        return f"'{name}' is in {' and '.join(c['subject'] for c in found)}: set the subject."
    return (f"Chapter '{name}' is not in the {pack(slug).get('name') or 'exam'} syllabus{' for ' + subject if subject else ''}. "
            f"Closest: {', '.join(suggest(name, subject, slug))}.")


def class_map(slug=None):
    """{subject: {number: 11 | 12}} for chapter_name.CLASS; {} for a pack without families."""
    out = {}
    for c in chapters(slug):
        if c['class']:
            out.setdefault(c['subject'], {})[c['number']] = c['class']
    return out


def check_classes():
    """CLASSES is by position: its length must equal each subject's chapter count (run by the suite)."""
    s = home_slug()
    got = {sub: len([f for f in pack(s)['families'] if f['subject'] == sub]) for sub in pack(s)['subjects']}
    return {sub: (n, len(CLASSES.get(s, {}).get(sub, []))) for sub, n in got.items() if CLASSES.get(s) and n != len(CLASSES[s].get(sub, []))}


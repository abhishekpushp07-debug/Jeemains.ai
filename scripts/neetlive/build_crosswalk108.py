"""LOCAL Phase 108 C: builds backend/assets/exams/app_chapters_v1.json (the app's 84 chapters, a copy) and chapter_crosswalk_v1.json
(our 82 official NMC chapters → the app's key: `app_chapter` primary + `app_chapters` list, topic-level for the splits).
Run: python scripts/neetlive/build_crosswalk108.py   (idempotent; reads the private package only for chapters.json)"""
import hashlib, json
from pathlib import Path

PKG = Path('/app/memory/neetlive/incoming/pkg_20261218/NEETLIVE_Data_Handover/chapters.json')
OURS = Path('/app/backend/tejas/exam_packs/neet-ug.json')
OUT = Path('/app/backend/assets/exams')
# official name → (primary app chapter, {topic: app chapter} for a split)
MANUAL = {
    ('Physics', 'Units and Measurements'): ('Units & Measurements', None),
    ('Physics', 'Motion in a Straight Line'): ('Kinematics', None),
    ('Physics', 'Motion in a Plane'): ('Kinematics', {'Vectors': 'Kinematics', 'Projectile motion': 'Kinematics', 'Relative velocity': 'Kinematics', 'Uniform circular motion': 'Circular Motion'}),
    ('Physics', 'Work, Energy and Power'): ('Work Energy Power', {'Work-energy theorem': 'Work Energy Power', 'Potential energy': 'Work Energy Power', 'Power': 'Work Energy Power', 'Collisions': 'Centre of Mass & Collisions'}),
    ('Physics', 'System of Particles and Rotational Motion'): ('Rotational Motion', {'Centre of mass': 'Centre of Mass & Collisions', 'Torque and angular momentum': 'Rotational Motion', 'Moment of inertia': 'Rotational Motion', 'Rolling motion': 'Rotational Motion'}),
    ('Physics', 'Mechanical Properties of Solids'): ('Elasticity', None),
    ('Physics', 'Mechanical Properties of Fluids'): ('Fluid Mechanics', None),
    ('Physics', 'Thermal Properties of Matter'): ('Thermal Properties', None),
    ('Physics', 'Electric Charges and Fields'): ('Electrostatics', None),
    ('Physics', 'Electrostatic Potential and Capacitance'): ('Capacitance', {'Electric potential': 'Electrostatics', 'Capacitors': 'Capacitance', 'Dielectrics': 'Capacitance', 'Energy stored': 'Capacitance'}),
    ('Physics', 'Moving Charges and Magnetism'): ('Magnetic Effects of Current', None),
    ('Physics', 'Magnetism and Matter'): ('Magnetism & Matter', None),
    ('Physics', 'Ray Optics and Optical Instruments'): ('Ray Optics', None),
    ('Physics', 'Dual Nature of Radiation and Matter'): ('Dual Nature', None),
    ('Physics', 'Semiconductor Electronics'): ('Semiconductors', None),
    ('Physics', 'Experimental Skills'): (None, None),   # no app chapter (question for the app team)
    ('Chemistry', 'Some Basic Concepts of Chemistry'): ('Mole Concept', None),
    ('Chemistry', 'Structure of Atom'): ('Atomic Structure', None),
    ('Chemistry', 'Classification of Elements and Periodicity in Properties'): ('Periodic Properties', None),
    ('Chemistry', 'Chemical Bonding and Molecular Structure'): ('Chemical Bonding', None),
    ('Chemistry', 'Equilibrium'): ('Chemical Equilibrium', {'Chemical equilibrium': 'Chemical Equilibrium', 'Ionic equilibrium': 'Ionic Equilibrium', 'pH and buffers': 'Ionic Equilibrium', 'Solubility product': 'Ionic Equilibrium'}),
    ('Chemistry', 'p-Block Elements'): ('p-Block', None),
    ('Chemistry', 'd- and f-Block Elements'): ('d & f Block', None),
    ('Chemistry', 'Purification and Characterisation of Organic Compounds'): ('Purification & Characterisation', None),
    ('Chemistry', 'Some Basic Principles of Organic Chemistry'): ('General Organic Chemistry', None),
    ('Chemistry', 'Organic Compounds Containing Halogens'): ('Haloalkanes & Haloarenes', None),
    ('Chemistry', 'Organic Compounds Containing Oxygen'): ('Alcohols Phenols & Ethers', {'Alcohols, phenols and ethers': 'Alcohols Phenols & Ethers', 'Aldehydes and ketones': 'Aldehydes Ketones & Carboxylic Acids', 'Carboxylic acids': 'Aldehydes Ketones & Carboxylic Acids'}),
    ('Chemistry', 'Organic Compounds Containing Nitrogen'): ('Amines', None),
    ('Chemistry', 'Principles Related to Practical Chemistry'): ('Practical Chemistry', None),
}


def main():
    raw = PKG.read_bytes()
    app = json.loads(raw)['chapters']
    keys = {c['key'] for c in app}
    by = {(c['subject'], c['chapter']): c['key'] for c in app}
    (OUT / 'app_chapters_v1.json').write_text(json.dumps({'version': 1, 'source': 'Witcircle NEETLIVE_Data_Handover 2026-12-18 chapters.json',
        'source_sha256': hashlib.sha256(raw).hexdigest(), 'chapters': [{k: c[k] for k in ('key', 'subject', 'chapter', 'class', 'order')} for c in app]}, indent=1, ensure_ascii=False) + '\n')
    rows = []
    for f in json.loads(OURS.read_text())['chapters']['families']:
        subj, name = f['subject'], f['family']
        app_subj = 'Biology' if subj in ('Botany', 'Zoology') else subj
        if (subj, name) in MANUAL:
            prim, split = MANUAL[(subj, name)]
        else:
            prim, split = (name if (app_subj, name) in by else None), None
        pkey = f'{app_subj}|{prim}' if prim else None
        topics = {t: f'{app_subj}|{split[t]}' for t in f['topics']} if split else {t: pkey for t in f['topics']}
        lst = sorted({v for v in topics.values() if v} | ({pkey} if pkey else set()), key=lambda k: (k != pkey, k))
        rows.append({'subject': subj, 'chapter': name, 'app_chapter': pkey, 'app_chapters': lst, 'topics': topics, 'match': 'none' if not pkey else 'split' if split else 'exact' if (app_subj, name) in by else 'renamed'})
        if not pkey:   # Phase 109 (REQ-711): the app team's per-question rule; nothing matched → null / [] (no Quiz rather than a wrong one)
            rows[-1]['match'] = 'per_question'
            rows[-1]['reason'] = 'Per question by its experiment (app team table, pkg_v2 APP_TEAM_REPLY_P108.md section 3): the rules below, first match wins; anything else stays null so that no wrong Quiz opens'
            # The app team's full table (pkg_v2 APP_TEAM_REPLY_P108.md §3). First match wins: the experiment before the instrument it uses
            # (a Young's modulus question that mentions a screw gauge is Elasticity); Measuring instruments last, also by its topic alone.
            R = lambda kws, key, topic='Standard experiments': {'topic': topic, 'keywords': kws, 'app_chapter': key}
            rows[-1]['rules'] = [
                {'subject': 'Chemistry', 'keywords': [], 'app_chapter': 'Chemistry|Practical Chemistry'},
                R(["young's modulus", 'young\u2019s modulus', 'youngs modulus', "searle"], 'Physics|Elasticity'),
                R(['surface tension', 'viscosity', 'terminal velocity', 'capillary rise'], 'Physics|Fluid Mechanics'),
                R(['resonance tube', 'speed of sound', 'velocity of sound'], 'Physics|Waves'),
                R(['specific heat', 'method of mixtures', 'calorimeter'], 'Physics|Thermal Properties'),
                R(['resistivity', "ohm's law", 'ohm\u2019s law', 'metre bridge', 'meter bridge', 'potentiometer'], 'Physics|Current Electricity'),
                R(['p-n junction', 'pn junction', 'p\u2013n junction', 'zener', 'diode'], 'Physics|Semiconductors'),
                R(['focal length', 'mirror', 'lens', 'refractive index', 'prism'], 'Physics|Ray Optics'),
                R(['pendulum'], 'Physics|Oscillations'),
                R(['galvanometer', 'figure of merit'], 'Physics|Magnetic Effects of Current'),
                R(['vernier', 'screw gauge', 'calliper', 'caliper', 'metre scale', 'meter scale'], 'Physics|Units & Measurements', 'Measuring instruments'),
            ]
            assert all(r['app_chapter'] in keys for r in rows[-1]['rules']), 'rule keys must be exact app keys'
    bad = [r for r in rows for k in r['app_chapters'] if k not in keys]
    assert not bad, bad
    (OUT / 'chapter_crosswalk_v1.json').write_text(json.dumps({'version': '1.1', 'note': 'Our official NMC chapter → the Witcircle app chapter key (additive app_chapter / app_chapters). NeetLive only.',
                                                               'chapters': rows}, indent=1, ensure_ascii=False) + '\n')
    from collections import Counter
    print('CROSSWALK108', len(rows), dict(Counter(r['match'] for r in rows)), 'unmapped app keys', sorted(keys - {k for r in rows for k in r['app_chapters']}))


if __name__ == '__main__':
    main()

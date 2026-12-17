"""Phase 62: subtopic -> NCERT section alignment (order-preserving; an unnamed introduction merges into the next section)."""
from features.witcards.engine.rollout import section_map


def test_section_map_current_electricity():
    heads = ["Introduction", "Electric Current", "Electric Currents In\nCONDUCTORS", "Ohm’S Law", "Drift Of Electrons And\nTHE ORIGIN",
             "Limitations Of Ohm’S Law", "Resistivity Of Various Materials", "Temperature Dependence\nOF RESISTIVITY", "Electrical Energy, Power",
             "Cells, Emf, Internal\nRESISTANCE", "Cells In Series And In\nPARALLEL", "Kirchhoff’S Rules", "Wheatstone Bridge"]
    secs = {f"3.{i}": h + "\nbody" for i, h in enumerate(heads, 1)}
    names = ["Electric Current", "Electric Currents in Conductors", "Ohm’s Law", "Drift of Electrons and the Origin of Resistivity",
             "Limitations of Ohm’s Law", "Resistivity of Various Materials", "Temperature Dependence of Resistivity", "Electrical Energy, Power",
             "Cells, EMF, Internal Resistance", "Cells in Series and in Parallel", "Kirchhoff’s Rules", "Wheatstone Bridge"]
    subs = {f"s{i:02d}": n for i, n in enumerate(names, 1)}
    sec_of, merged = section_map(secs, subs)
    assert [sec_of[s] for s in subs] == [f"3.{i}" for i in range(2, 14)]
    assert merged["3.2"].startswith("Introduction")  # 3.1 joins the first owned section


def test_section_map_motion_in_a_straight_line():
    secs = {"2.1": "Introduction\nx", "2.2": "Instantaneous Velocity And\nSPEED\nx", "2.3": "Acceleration\nx", "2.4": "Kinematic Equations For\nUNIFORMLY ACCELERATED MOTION\nx"}
    subs = {"s01": "Instantaneous Velocity and Speed", "s02": "Acceleration", "s03": "Kinematic Equations for Uniformly Accelerated Motion"}
    assert section_map(secs, subs)[0] == {"s01": "2.2", "s02": "2.3", "s03": "2.4"}

"""Pockets 1.1.8-1.1.10: MCC's quota, course and category words, each with a short code, plain words and who may take it.

Keys are MCC's own descriptions with spaces removed and lower-cased (the two reads split long words differently).
`open_to` says which students may take the seat: "all" (any NEET candidate), or the condition the student must meet;
`kind` groups seats for the tools (aiq, open, deemed, central, esic, internal, nri, minority, cw, nursing).
"""

QUOTAS = {
    "allindia": ("AI", "All India 15%", "all", "aiq"),
    "openseatquota": ("OS", "Open seat (AIIMS / JIPMER / central)", "all", "open"),
    "deemed/paidseatsquota": ("PS", "Deemed university paid seat", "all", "deemed"),
    "self-financedmeritseat": ("SF", "Self-financed merit seat", "all", "deemed"),
    "non-residentindian": ("NRI", "NRI seat (deemed)", "NRI candidates and their wards, as MCC's NRI rules", "nri"),
    "delhiuniversityquota": ("DU", "Delhi University (85%)", "Delhi domicile under DU rules", "central"),
    "ipuniversityquota": ("IP", "IP University (85%)", "Delhi domicile under IP University rules", "central"),
    "aligarhmuslimuniversity(amu)quota": ("AMU", "AMU internal", "AMU internal candidates", "internal"),
    "non-residentindian(amu)quota": ("AN", "AMU NRI", "NRI candidates, AMU rules", "nri"),
    "(amu)selffinanceallindia": ("SA", "AMU self-finance All India", "all", "central"),
    "(amu)selffinanceinternal": ("SI", "AMU self-finance internal", "AMU internal candidates", "internal"),
    "internal-puducherryutdomicile": ("JP", "JIPMER Puducherry internal", "Puducherry UT domicile", "internal"),
    "employeesstateinsurancescheme(esi)": ("ESI", "ESIC insured persons' wards", "wards of ESI insured persons (certificate)", "esic"),
    "employeesstateinsuranceschemenursingquota(esi-ipquotanursing)": ("EN", "ESIC IP quota (B.Sc Nursing)", "wards of ESI insured persons (certificate)", "nursing"),
    "muslimminorityquota": ("MM", "Muslim minority (deemed)", "Muslim minority candidates", "minority"),
    "jainminorityquota": ("JM", "Jain minority (deemed)", "Jain minority candidates", "minority"),
    "muslimquota": ("MQ", "Jamia Muslim quota", "Muslim candidates, Jamia rules", "minority"),
    "muslimwomenquota": ("MW", "Jamia Muslim women", "Muslim women, Jamia rules", "minority"),
    "muslimobcquota": ("MO", "Jamia Muslim OBC", "Muslim OBC candidates, Jamia rules", "minority"),
    "muslimstquota": ("MS", "Jamia Muslim ST", "Muslim ST candidates, Jamia rules", "minority"),
    "jamiainternalquota": ("JI", "Jamia internal", "Jamia internal candidates", "internal"),
    "non-residentindian(jamia)quota": ("JN", "Jamia NRI", "NRI candidates, Jamia rules", "nri"),
    "foreigncountryquota": ("FC", "Foreign country (deemed)", "foreign nationals", "nri"),
    "delhincrchildren/widowsofpersonnelofthearmedforces(cw)quota": ("CW", "Armed forces children / widows (Delhi)", "CW candidates with a CW rank", "cw"),
    "delhincrchildren/widowsofpersonnelofthearmedforces(cw)duquota": ("DW", "Armed forces children / widows (DU)", "CW candidates with a CW rank", "cw"),
    "delhincrchildren/widowsofpersonnelofthearmedforces(cw)ipquota": ("IW", "Armed forces children / widows (IP)", "CW candidates with a CW rank", "cw"),
    "b.scnursingallindia": ("BS", "B.Sc Nursing All India", "female candidates where so marked", "nursing"),
    "b.scnursingdelhincr": ("BD", "B.Sc Nursing Delhi NCR", "Delhi NCR candidates", "nursing"),
    "b.scnursingdelhincrcwquota": ("BW", "B.Sc Nursing Delhi NCR CW", "CW candidates", "nursing"),
    "b.scnursingipcwquota": ("PW", "B.Sc Nursing IP CW", "CW candidates", "nursing"),
}

COURSES = {"mbbs": "MBBS", "bds": "BDS", "b.sc.nursing": "BSCN"}

# The seat's category (allotted category) and the candidate's own category; "GNYes" is MCC's General PwD.
SEAT_CATS = {"open": "OPEN", "obc": "OBC", "sc": "SC", "st": "ST", "ews": "EWS",
             "openpwd": "OPEN-PWD", "obcpwd": "OBC-PWD", "scpwd": "SC-PWD", "stpwd": "ST-PWD", "ewspwd": "EWS-PWD"}
CAND_CATS = {"general": "GEN", "obc": "OBC", "sc": "SC", "st": "ST", "ews": "EWS", "generalpwd": "GEN-PWD", "gnyes": "GEN-PWD",
             "obcpwd": "OBC-PWD", "scpwd": "SC-PWD", "stpwd": "ST-PWD", "ewspwd": "EWS-PWD"}

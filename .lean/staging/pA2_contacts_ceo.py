# Contacts A2 (never while tests/regress_all.sh runs): the CEO dashboard's GET /api/ceo/contacts.
# Applies only if every old line is found exactly once; otherwise changes nothing.
import os, shutil, sys
B = "/app/backend/"
S = "/app/.lean/staging/"
p = B + "server.py"
s = open(p).read()
old_imp = "import rf_numbers\nimport contacts\n"
old_reg = '''api.include_router(rf_numbers.make_router(db))  # Rapid Fire guests and players: owner page /api/owner/rapid + CEO /api/ceo/rapid/guests
'''
if s.count(old_imp) != 1 or s.count(old_reg) != 1 or os.path.exists(B + "contacts_ceo.py"):
    print("NOT APPLIED"); sys.exit(1)
shutil.copy(S + "contacts_ceo.py", B + "contacts_ceo.py")
shutil.copy(S + "test_contacts_ceo.py", B + "tests/test_contacts_ceo.py")
s = s.replace(old_imp, old_imp + "import contacts_ceo\n")
s = s.replace(old_reg, old_reg + '''api.include_router(contacts_ceo.make_router(db))  # "Dost dhundo" for the CEO dashboard: GET /api/ceo/contacts (CEO bearer token)
''')
open(p, "w").write(s)
print("applied: backend/contacts_ceo.py, backend/tests/test_contacts_ceo.py, server.py")

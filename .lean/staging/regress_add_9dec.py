# After gate C ends (never while tests/regress_all.sh runs): add the 9 Dec suites to the gate, before the width loop.
import sys
p = "/app/tests/regress_all.sh"
s = open(p).read()
anchor = 'run "matched_bank_look 390+340" python3 tests/matched_bank_look_check.py\n'
add = '''run "aits analysis button 390 (9 Dec: steady, Shine layer)" python3 tests/aits_button_check.py 390 844
run "aits analysis button 340 (9 Dec)" python3 tests/aits_button_check.py 340 720
run "player fit 390 (9 Dec: Previous, options two a row)" python3 tests/player_fit_check.py gate 390 844
run "player fit 340 (9 Dec)" python3 tests/player_fit_check.py gate 340 720
'''
if s.count(anchor) != 1 or "aits_button_check" in s:
    print("NOT APPLIED"); sys.exit(1)
open(p, "w").write(s.replace(anchor, anchor + add)); print("applied")

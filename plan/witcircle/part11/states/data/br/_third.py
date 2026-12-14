import sys
sys.path.insert(0, '/app/plan/witcircle/part11/states')
import br_cut
problems, groups, colleges, used, lists = br_cut.collect()
third = br_cut.compare(groups, problems)
print("problems", problems)
for t in third:
    print(t["doc"], t["board_groups"], "same", t["same"], "n", t["n"])
    for x in t["differ"][:4]: print("   differ", x)
    for x in t["board_only"][:4]: print("   board only", x)
    for x in t["ours_only"][:4]: print("   ours only", x)
print("colleges", len(colleges))
for cid, c in sorted(colleges.items()): print(" ", cid[:70], sorted(c["years"]), sorted(c["courses"]), len(c["names"]))

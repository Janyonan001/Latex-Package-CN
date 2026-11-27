import re

data = open(r'F:\pgf\_full.txt', encoding='utf-8', errors='replace').read()
pages = data.split('\f')

# 关键区间首尾页
targets = [1, 57, 71, 78, 82, 93, 102, 108, 120, 125, 139, 148, 373, 403, 470, 477, 501, 508, 518, 529, 534, 548, 552, 556, 563, 568, 593, 595, 619, 635, 643, 651, 655, 664, 690, 790, 829, 848, 861, 889, 933, 937, 939, 976, 1048, 1061, 1084, 1149, 1225, 1313, 1335, 1339, 1369, 1376, 1398, 1433, 1435, 1449, 1450, 1515]

for t in targets:
    p = pages[t-1]
    lines = [l.strip() for l in p.splitlines() if l.strip()]
    # 取前 6 个非空行
    head = ' | '.join(lines[:6])
    print(f"--- p{t}: {head[:150]}")

print("\n=== 混合页抽查 ===")
for t in [551, 649, 654, 657, 687, 733, 767, 819, 831, 873, 902, 917, 938, 971, 1021, 1158, 1277, 1320, 1349, 1445, 1447]:
    p = pages[t-1]
    lines = [l.strip() for l in p.splitlines() if l.strip()]
    head = ' | '.join(lines[:6])
    print(f"--- p{t}: {head[:150]}")

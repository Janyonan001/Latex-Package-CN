import re

data = open(r'F:\pgf\_full.txt', encoding='utf-8', errors='replace').read()
pages = data.split('\f')

# 甄别疑似英文页（排除大块连续 Lua 文档区 470-649、125-139、1449-1515 后）
suspects = [57, 71, 78, 82, 93, 102, 108, 109, 111, 120, 148, 373, 374, 375, 403, 508,
            651, 655, 664, 665, 690, 790, 829, 848, 849, 861, 889, 890, 891, 892,
            933, 937, 939, 976, 1048, 1061, 1084, 1086, 1087, 1088, 1149,
            1225, 1313, 1335, 1339, 1369, 1376, 1398, 1433, 1435]

HAN = re.compile(r'[\u4e00-\u9fff]')
for t in suspects:
    p = pages[t-1]
    han = len(HAN.findall(p))
    lines = [l.strip() for l in p.splitlines() if l.strip()]
    head = ' | '.join(lines[:4])
    print(f"p{t:>4} 汉字{han:>4}: {head[:110]}")

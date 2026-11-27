import os, re, glob

# 扫描 F:\pgf 下所有 .tex 文件（顶层章节文件）
files = sorted(glob.glob(r'F:\pgf\*.tex'))
HAN = re.compile(r'[\u4e00-\u9fff]')
LAT = re.compile(r'[A-Za-z]')

print(f"{'文件':<50} {'汉字':>7} {'字母':>8} {'字母占比':>8}")
for f in files:
    name = os.path.basename(f)
    with open(f, encoding='utf-8', errors='replace') as fh:
        txt = fh.read()
    han = len(HAN.findall(txt))
    lat = len(LAT.findall(txt))
    total = han + lat
    ratio = lat / total if total else 0
    flag = "  <<< 未翻译/部分翻译" if (total > 2000 and ratio > 0.65) or (total > 500 and ratio > 0.85) else ""
    print(f"{name:<50} {han:>7} {lat:>8} {ratio:>7.1%}{flag}")

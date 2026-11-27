import re, sys

data = open(r'F:\pgf\_full.txt', encoding='utf-8', errors='replace').read()
pages = data.split('\f')

HAN = re.compile(r'[\u4e00-\u9fff]')
LAT = re.compile(r'[A-Za-z]')

en_pages = []
mixed = []
for i, p in enumerate(pages, 1):
    han = len(HAN.findall(p))
    lat = len(LAT.findall(p))
    body = len(p.strip())
    if body < 40:
        continue  # near-empty page (figure / cover / blank)
    if lat > 400 and han < 40:
        en_pages.append((i, han, lat))
    elif lat > 150 and han < 60 and han > 0:
        mixed.append((i, han, lat))

print("=== 主要英文页（lat>400 且 han<40）===")
print(len(en_pages), "pages")
# 压缩成区间
def ranges(items):
    nums = sorted(items)
    out = []
    start = prev = nums[0][0]
    for it in nums[1:]:
        if it[0] == prev + 1:
            prev = it[0]
        else:
            out.append((start, prev))
            start = prev = it[0]
    out.append((start, prev))
    return out

for a, b in ranges(en_pages):
    print(f"p{a}-{b}" if a != b else f"p{a}")

print()
print("=== 中英混合页（150<lat 且 0<han<60）===")
print(len(mixed), "pages")
for a, b in ranges(mixed):
    print(f"p{a}-{b}" if a != b else f"p{a}")

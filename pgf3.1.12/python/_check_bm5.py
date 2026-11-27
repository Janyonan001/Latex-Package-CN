import re, zlib

data = open(r'F:\pgf\pgfmanual.pdf', 'rb').read()
streams = []
for m in re.finditer(rb'stream\r?\n(.*?)endstream', data, re.S):
    raw = m.group(1)
    for prefix in [raw, raw.rstrip(b'\r\n'), raw.lstrip()]:
        try:
            streams.append(zlib.decompress(prefix))
            break
        except Exception:
            continue

all_text = b'\n'.join(streams)

# 所有 /Title 出现
idxs = [m.start() for m in re.finditer(rb'/Title', all_text)]
print(f"/Title 出现次数: {len(idxs)}")
for i in idxs[:10]:
    ctx = all_text[i:i+150]
    print(f"  ...{ctx}...")
    print()

# 也检查未解压原文件中
idxs2 = [m.start() for m in re.finditer(rb'/Title', data)]
print(f"原文件 /Title 出现次数: {len(idxs2)}")
for i in idxs2[:5]:
    print("  原文:", data[max(0,i-50):i+120])

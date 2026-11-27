import re, zlib

def scan(path, label):
    data = open(path, 'rb').read()
    streams = []
    for m in re.finditer(rb'stream\r?\n(.*?)endstream', data, re.S):
        raw = m.group(1)
        # 尝试解压
        for prefix in [raw, raw.rstrip(b'\r\n'), raw.lstrip()]:
            try:
                d = zlib.decompress(prefix)
                streams.append(d)
                break
            except Exception:
                continue
    all_text = b'\n'.join(streams)
    print(f"=== {label}：解压流 {len(streams)} 个 ===")
    for pat in [rb'/Type\s*/Outlines', rb'/Outlines\s+\d+\s+\d+\s+R', rb'/Title\s*\(', rb'/Title\s*<',
                rb'/First\s+\d+\s+\d+\s+R', rb'/Last\s+\d+\s+\d+\s+R', rb'/Parent\s+\d+\s+\d+\s+R',
                rb'/Count\s+-?\d+', rb'/Dest\s*\[', rb'/Type\s*/Catalog']:
        ms = re.findall(pat, all_text)
        if ms:
            print(f"  {pat.decode():<40} {len(ms)} 处  示例: {ms[:4]}")
    return all_text

scan(r'F:\pgf\_bmtest.pdf', '最小测试')
print()
scan(r'F:\pgf\pgfmanual.pdf', '手册 PDF')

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

# 提取 /Title 值（hex 或括号形式）
titles_hex = re.findall(rb'/Title\s*<([^>]*)>', all_text)
titles_str = re.findall(rb'/Title\s*\(([^)]*)\)', all_text)
print(f"hex 格式 Title 数: {len(titles_hex)}，括号格式 Title 数: {len(titles_str)}")

# 解码 hex 格式（UTF-16BE 常见）
def decode_hex(h):
    try:
        b = bytes.fromhex(h.decode('ascii'))
        if b.startswith(b'\xfe\xff'):
            return b[2:].decode('utf-16-be', errors='replace')
        if b.startswith(b'\xff\xfe'):
            return b[2:].decode('utf-16-le', errors='replace')
        return b.decode('utf-8', errors='replace')
    except Exception:
        return '<解码失败>'

print("\n=== 前 15 个书签标题 ===")
for h in titles_hex[:15]:
    print("  ", decode_hex(h))
for s in titles_str[:5]:
    print("  (括号) ", s.decode('latin1', errors='replace'))

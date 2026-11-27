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

def get_obj(n):
    # 在解压流中找 "n 0 obj"
    pat = re.compile(rb'(?m)^%d\s+0\s+obj(.*?)(?:endobj|$)' % n)
    m = pat.search(all_text)
    if not m:
        return None
    return m.group(1).strip()

def decode_str(s):
    s = s.strip()
    if s.startswith(b'<') and s.endswith(b'>'):
        h = s[1:-1]
        try:
            b = bytes.fromhex(h.decode('ascii'))
        except Exception:
            return h.decode('latin1', errors='replace')
        if b.startswith(b'\xfe\xff'):
            return b[2:].decode('utf-16-be', errors='replace')
        if b.startswith(b'\xff\xfe'):
            return b[2:].decode('utf-16-le', errors='replace')
        return b.decode('utf-8', errors='replace')
    # 括号形式
    if s.startswith(b'('):
        # 简单处理转义
        return re.sub(rb'\\([()\\])', rb'\1', s).decode('latin1', errors='replace')
    return s.decode('latin1', errors='replace')

# 抽查书签标题对象（从 /Title N 0 R 引用的对象号）
samples = [4779, 4775, 4771, 4767, 4763, 4605, 67747]
for n in samples:
    obj = get_obj(n)
    if obj is None:
        print(f"对象 {n}: 未找到")
        continue
    val = decode_str(obj)
    print(f"对象 {n}: {val[:80]}")

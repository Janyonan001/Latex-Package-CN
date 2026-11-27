import re, zlib, struct

data = open(r'F:\pgf\pgfmanual.pdf', 'rb').read()

# 解析 xref 流定位对象
# 简化：遍历所有对象流，按对象流头部提取对象
def parse_objstm(stream):
    """解析对象流：返回 {objnum: content_bytes}"""
    header = re.match(rb'<<\s*(.*?)\s*>>\s*stream\r?\n', stream, re.S)
    if not header:
        return {}
    dic = header.group(1)
    body = stream[header.end():]
    if body.endswith(b'\r\n'):
        body = body[:-2]
    elif body.endswith(b'\n'):
        body = body[:-1]
    # 提取 N 和 First
    n = int(re.search(rb'/N\s+(\d+)', dic).group(1))
    first = int(re.search(rb'/First\s+(\d+)', dic).group(1))
    # 头部数字对
    nums = body[:first].split()
    objs = {}
    for i in range(n):
        objnum = int(nums[2*i])
        off = int(nums[2*i+1])
        end = int(nums[2*i+2]) if i < n-1 else len(body) - first
        objs[objnum] = body[first+off : first+end]
    return objs

all_objs = {}
for m in re.finditer(rb'(\d+)\s+\d+\s+obj\s*<<(.*?)>>\s*stream\r?\n(.*?)endstream', data, re.S):
    num = int(m.group(1))
    dic = m.group(2)
    raw = m.group(3)
    if b'ObjStm' in dic:
        try:
            d = zlib.decompress(raw)
            all_objs.update(parse_objstm(d))
        except Exception:
            pass
    elif b'FlateDecode' in dic:
        try:
            all_objs[num] = zlib.decompress(raw)
        except Exception:
            pass
    else:
        all_objs[num] = raw

print(f"解析出 {len(all_objs)} 个对象")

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
    if s.startswith(b'('):
        return re.sub(rb'\\([()\\])', rb'\1', s).decode('latin1', errors='replace')
    return s.decode('latin1', errors='replace')

# 抽查书签标题对象
for n in [4779, 4775, 4771, 4767, 4763, 67747, 4778, 4774]:
    if n in all_objs:
        print(f"对象 {n}: {decode_str(all_objs[n])[:90]}")
    else:
        print(f"对象 {n}: 未找到")

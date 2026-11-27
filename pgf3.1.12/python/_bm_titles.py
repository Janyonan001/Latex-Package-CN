# -*- coding: utf-8 -*-
"""Extract PDF outline (bookmark) titles from pgfmanual.pdf, resolving
indirect references and ObjStm (object stream) objects."""
import zlib, re, io, sys

PDF = r'F:\pgf\pgfmanual.pdf'
raw = io.open(PDF, 'rb').read()

# ---- 1. Collect all objects (direct + from ObjStm) ----
# a) direct objects outside streams: (\d+) (\d+) obj ... endobj
objects = {}  # objnum -> bytes (raw content between obj and endobj)
for m in re.finditer(rb'(\d+)\s+(\d+)\s+obj\b(.*?)endobj', raw, re.S):
    num = int(m.group(1))
    objects[num] = m.group(3)

# b) object streams (ObjStm): decompress, then split into contained objects
objstm_map = {}  # objnum -> (first_offset, dict_bytes)
for m in re.finditer(rb'(\d+)\s+(\d+)\s+obj\b(.*?)endobj', raw, re.S):
    num = int(m.group(1))
    content = m.group(3)
    if b'/Type /ObjStm' in content or b'/Type/ObjStm' in content:
        dm = re.search(rb'stream\r?\n(.*?)\r?\nendstream', content, re.S)
        if dm:
            try:
                data = zlib.decompress(dm.group(1))
                objstm_map[num] = (data, content)
            except Exception:
                pass

# parse each ObjStm
for stmnum, (data, content) in objstm_map.items():
    nm = re.search(rb'/N\s+(\d+)', content)
    fm = re.search(rb'/First\s+(\d+)', content)
    if not nm or not fm:
        continue
    n = int(nm.group(1))
    first = int(fm.group(1))
    # entries table: first n "objnum offset" pairs (compact, several per line)
    pairs = re.findall(rb'(\d+)\s+(\d+)', data)[:n]
    if len(pairs) < n:
        continue
    for idx, (onum, off) in enumerate(pairs[:n]):
        start = first + int(off)
        end = first + int(pairs[idx+1][1]) if idx + 1 < n else len(data)
        body = data[start:end].lstrip(b'\r\n')
        objects.setdefault(int(onum), body)

print('对象总数（含对象流）:', len(objects))

# ---- 2. Find /Outlines root and walk outline items ----
catalog = objects.get(1, b'')
om = re.search(rb'/Outlines\s+(\d+)\s+(\d+)\s+R', catalog)
if not om:
    # catalog may be in another object; search all for /Type /Catalog
    for num, obj in objects.items():
        if b'/Type /Catalog' in obj:
            om2 = re.search(rb'/Outlines\s+(\d+)\s+(\d+)\s+R', obj)
            if om2:
                om = om2
                break
if not om:
    print('未找到 /Outlines 引用')
    sys.exit(1)
root = int(om.group(1))
print('Outlines 根对象:', root)

def unescape_pdf_string(s):
    """Decode PDF string escapes: \\ddd octal, \\(, \\), \\\\, \\n etc."""
    out = bytearray()
    i = 0
    while i < len(s):
        c = s[i]
        if c == 0x5C and i + 1 < len(s):  # backslash
            nxt = s[i+1]
            if nxt in b'()\\':
                out.append(nxt); i += 2
            elif nxt in b'nrtbf':
                out.append({ord('n'):10, ord('r'):13, ord('t'):9, ord('b'):8, ord('f'):12}[nxt]); i += 2
            elif nxt in b'01234567':
                j = i + 1
                val = 0
                while j < min(i+4, len(s)) and s[j] in b'01234567':
                    val = val*8 + (s[j] - 48); j += 1
                out.append(val); i = j
            else:
                out.append(nxt); i += 2
        else:
            out.append(c); i += 1
    return bytes(out)

def decode_title_bytes(b):
    if b.startswith(b'\xfe\xff'):
        try:
            return b.decode('utf-16-be')
        except Exception:
            pass
    try:
        return b.decode('utf-8')
    except Exception:
        return b.decode('latin-1')

def get_title_text(objnum):
    obj = objects.get(objnum, b'').strip()
    if not obj:
        return None
    # direct string object: (text) or <hex>
    m = re.match(rb'^\(((?:[^()\\]|\\.)*)\)\s*$', obj)
    if m:
        return decode_title_bytes(unescape_pdf_string(m.group(1)))
    m = re.match(rb'^<((?:[0-9A-Fa-f]{2})+)>\s*$', obj)
    if m:
        try:
            return bytes.fromhex(m.group(1).decode('ascii')).decode('utf-16-be')
        except Exception:
            return None
    # title inline in dict
    m = re.search(rb'/Title\s*\(((?:[^()\\]|\\.)*)\)', obj)
    if m:
        return decode_title_bytes(unescape_pdf_string(m.group(1)))
    m = re.search(rb'/Title\s+(\d+)\s+(\d+)\s+R', obj)
    if m:
        return get_title_text(int(m.group(1)))
    m = re.search(rb'/Title\s*<((?:[0-9A-Fa-f]{2})+)>', obj)
    if m:
        try:
            return bytes.fromhex(m.group(1).decode('ascii')).decode('utf-16-be')
        except Exception:
            return None
    return None

def walk_outline(objnum, depth, out, max_items=200):
    if len(out) >= max_items:
        return
    obj = objects.get(objnum, b'')
    if not obj:
        return
    t = get_title_text(objnum)
    out.append(('  ' * depth) + (t if t else '<?>'))
    fm = re.search(rb'/First\s+(\d+)\s+(\d+)\s+R', obj)
    if fm:
        child = int(fm.group(1))
        while child:
            walk_outline(child, depth + 1, out)
            nm = re.search(rb'/Next\s+(\d+)\s+(\d+)\s+R', objects.get(child, b''))
            child = int(nm.group(1)) if nm else 0
    return

titles = []
walk_outline(root, 0, titles)
print('抽取书签标题数:', len(titles))
print('--- 前 30 个 ---')
for t in titles[:30]:
    print(t)
print('--- 含中文的标题数 ---')
cn = sum(1 for t in titles if any('\u4e00' <= c <= '\u9fff' for c in t))
print(cn, '/', len(titles))

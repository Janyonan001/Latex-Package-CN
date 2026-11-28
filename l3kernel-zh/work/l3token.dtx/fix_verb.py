import pathlib, re
p = pathlib.Path('C001.txt')
text = p.read_text(encoding='utf-8')

blocks = {}
order = []
cur = None
for line in text.split('\n'):
    m = re.match(r'^###SEG (\d+)###$', line)
    if m:
        cur = int(m.group(1))
        blocks[cur] = []
        order.append(cur)
    elif cur is not None:
        blocks[cur].append(line)

def is_prose(l):
    s = l.strip()
    if not s: return False
    if s.startswith('\\'): return False
    if s.startswith('|'): return False
    if s.startswith('^^A'): return False
    return True

b = blocks[5]
# Merge 770+771
merged = b[770].rstrip() + b[771]  # remove trailing space from 770
# Actually original: '例如 \cs{peek_regex:nTF} \\verb"{ ' + 'abc | [a-z] }" |{ } { }|'
# Should be: '例如 \cs{peek_regex:nTF} \\verb"{ abc | [a-z] }" |{ } { }|'
merged = b[770].rstrip() + ' ' + b[771]
print('merged:', repr(merged))

new = b[:770] + [merged] + b[772:]
# Find prose to split
split_j = -1
bestlen = 0
for j, l in enumerate(new):
    if j == 770: continue
    if is_prose(l) and len(l) > bestlen:
        bestlen = len(l)
        split_j = j
print('split at', split_j, repr(new[split_j]))
txt = new[split_j]
mid = len(txt)//2
best = -1
for off in range(0, len(txt)):
    for pos in (mid-off, mid+off):
        if 0 <= pos < len(txt) and txt[pos] in '，。；、':
            best = pos+1; break
    if best > 0: break
print('split point:', best)
new = new[:split_j] + [txt[:best], txt[best:]] + new[split_j+1:]
blocks[5] = new
print('new len:', len(new))

out = []
for n in order:
    out.append(f'###SEG {n:04d}###')
    out.extend(blocks[n])
p.write_text('\n'.join(out), encoding='utf-8', newline='')

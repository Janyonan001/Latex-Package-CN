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

# Iteratively fix: find any broken line ending in \m, \me, \met
# or \begin{function}[... incomplete
for iteration in range(20):
    fixed = False
    for seg in sorted(blocks):
        b = blocks[seg]
        # Find broken \meta
        for i in range(len(b)-1):
            s = b[i].rstrip()
            nxt = b[i+1]
            # Pattern: line ends with \m and next starts with 'eta{'
            if s.endswith('\\m') and nxt.startswith('eta{'):
                merged = s + nxt
                # Find prose to split (not near i)
                split_j = -1
                bestlen = 0
                for j, l in enumerate(b):
                    if j == i or j == i+1: continue
                    if is_prose(l) and len(l) > bestlen:
                        bestlen = len(l)
                        split_j = j
                if split_j < 0:
                    print(f'WARN seg {seg}: no prose to split for line {i}')
                    continue
                txt = b[split_j]
                mid = len(txt)//2
                best = -1
                for off in range(0, len(txt)):
                    for pos in (mid-off, mid+off):
                        if 0 <= pos < len(txt) and txt[pos] in '，。；、':
                            best = pos+1; break
                    if best > 0: break
                if best < 0: continue
                new = b[:i] + [merged] + b[i+2:]
                if split_j > i+1: split_j -= 1
                new = new[:split_j] + [txt[:best], txt[best:]] + new[split_j+1:]
                blocks[seg] = new
                b = new
                fixed = True
                print(f'seg {seg} line {i}: merged \\m split at {split_j}')
                break
            # Pattern: line ends with \me and next starts with 'ta{'
            if s.endswith('\\me') and nxt.startswith('ta{'):
                merged = s + nxt
                split_j = -1
                bestlen = 0
                for j, l in enumerate(b):
                    if j == i or j == i+1: continue
                    if is_prose(l) and len(l) > bestlen:
                        bestlen = len(l)
                        split_j = j
                if split_j < 0: continue
                txt = b[split_j]
                mid = len(txt)//2
                best = -1
                for off in range(0, len(txt)):
                    for pos in (mid-off, mid+off):
                        if 0 <= pos < len(txt) and txt[pos] in '，。；、':
                            best = pos+1; break
                    if best > 0: break
                if best < 0: continue
                new = b[:i] + [merged] + b[i+2:]
                if split_j > i+1: split_j -= 1
                new = new[:split_j] + [txt[:best], txt[best:]] + new[split_j+1:]
                blocks[seg] = new
                b = new
                fixed = True
                print(f'seg {seg} line {i}: merged \\me split at {split_j}')
                break
            # Pattern: line ends with \met and next starts with 'a{'
            if s.endswith('\\met') and nxt.startswith('a{'):
                merged = s + nxt
                split_j = -1
                bestlen = 0
                for j, l in enumerate(b):
                    if j == i or j == i+1: continue
                    if is_prose(l) and len(l) > bestlen:
                        bestlen = len(l)
                        split_j = j
                if split_j < 0: continue
                txt = b[split_j]
                mid = len(txt)//2
                best = -1
                for off in range(0, len(txt)):
                    for pos in (mid-off, mid+off):
                        if 0 <= pos < len(txt) and txt[pos] in '，。；、':
                            best = pos+1; break
                    if best > 0: break
                if best < 0: continue
                new = b[:i] + [merged] + b[i+2:]
                if split_j > i+1: split_j -= 1
                new = new[:split_j] + [txt[:best], txt[best:]] + new[split_j+1:]
                blocks[seg] = new
                b = new
                fixed = True
                print(f'seg {seg} line {i}: merged \\met split at {split_j}')
                break
            # Pattern: \begin{function}[EXP,pTF\n] or [EXP,p\nTF]
            if s.endswith('[EXP,pTF') and nxt.startswith(']{'):
                merged = s + nxt
                split_j = -1
                bestlen = 0
                for j, l in enumerate(b):
                    if j == i or j == i+1: continue
                    if is_prose(l) and len(l) > bestlen:
                        bestlen = len(l)
                        split_j = j
                if split_j < 0: continue
                txt = b[split_j]
                mid = len(txt)//2
                best = -1
                for off in range(0, len(txt)):
                    for pos in (mid-off, mid+off):
                        if 0 <= pos < len(txt) and txt[pos] in '，。；、':
                            best = pos+1; break
                    if best > 0: break
                if best < 0: continue
                new = b[:i] + [merged] + b[i+2:]
                if split_j > i+1: split_j -= 1
                new = new[:split_j] + [txt[:best], txt[best:]] + new[split_j+1:]
                blocks[seg] = new
                b = new
                fixed = True
                print(f'seg {seg} line {i}: merged [EXP,pTF split at {split_j}')
                break
            if s.endswith('[EXP,p') and nxt.startswith('TF]'):
                merged = s + nxt
                split_j = -1
                bestlen = 0
                for j, l in enumerate(b):
                    if j == i or j == i+1: continue
                    if is_prose(l) and len(l) > bestlen:
                        bestlen = len(l)
                        split_j = j
                if split_j < 0: continue
                txt = b[split_j]
                mid = len(txt)//2
                best = -1
                for off in range(0, len(txt)):
                    for pos in (mid-off, mid+off):
                        if 0 <= pos < len(txt) and txt[pos] in '，。；、':
                            best = pos+1; break
                    if best > 0: break
                if best < 0: continue
                new = b[:i] + [merged] + b[i+2:]
                if split_j > i+1: split_j -= 1
                new = new[:split_j] + [txt[:best], txt[best:]] + new[split_j+1:]
                blocks[seg] = new
                b = new
                fixed = True
                print(f'seg {seg} line {i}: merged [EXP,p split at {split_j}')
                break
    if not fixed:
        break

out = []
for n in order:
    out.append(f'###SEG {n:04d}###')
    out.extend(blocks[n])
p.write_text('\n'.join(out), encoding='utf-8', newline='')
print('done')

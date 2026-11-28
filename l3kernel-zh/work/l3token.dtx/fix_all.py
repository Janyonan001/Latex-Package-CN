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
    return True

def merge_and_split(seg, idx):
    """Merge line idx with idx+1 (fixing broken \meta), then split a prose line elsewhere to compensate."""
    b = blocks[seg]
    merged = b[idx] + b[idx+1]
    # Find a prose line to split (not near the merged area, prefer longer lines)
    candidates = []
    for j, l in enumerate(b):
        if j == idx or j == idx+1: continue
        if is_prose(l) and len(l) > 15:
            candidates.append((len(l), j))
    candidates.sort(reverse=True)
    if not candidates:
        print(f'WARN seg {seg}: no prose to split')
        return b
    # Pick the longest prose line
    _, split_j = candidates[0]
    text = b[split_j]
    # Split at a punctuation
    mid = len(text)//2
    best = -1
    for off in range(0, len(text)):
        for pos in (mid-off, mid+off):
            if 0 <= pos < len(text) and text[pos] in '，。；、':
                best = pos+1
                break
        if best > 0: break
    if best < 0:
        for off in range(0, len(text)):
            for pos in (mid-off, mid+off):
                if 0 <= pos < len(text) and text[pos] == ' ':
                    best = pos+1
                    break
            if best > 0: break
    if best < 0:
        print(f'WARN seg {seg}: cannot split line {split_j}')
        return b
    new = b[:idx] + [merged] + b[idx+2:]
    # Adjust split_j if it's after idx+1
    if split_j > idx+1:
        split_j -= 1
    new = new[:split_j] + [text[:best], text[best:]] + new[split_j+1:]
    blocks[seg] = new
    return new

# Fix each broken \meta split
fixes = [
    (4, 15),
    (5, 262),
    (5, 322),
    (5, 571),
    (5, 584),
    (5, 596),
    (5, 610),
    (5, 622),
]
for seg, idx in fixes:
    new = merge_and_split(seg, idx)
    print(f'seg {seg} line {idx}: fixed, new len {len(new)}')

# Now fix the \begin{function} splits
# seg 5 line 268: '\begin{function}[EXP,p' + 'TF]{\token_if_other:N}'
# seg 5 line 219: '\begin{function}[EXP,pTF' + ']{\token_if_parameter:N}'
# seg 5 line 229: '\begin{function}[EXP,pTF]{\' + 'token_if_math_superscript:N}'
b5 = blocks[5]

# For line 268+269 merge
merged_268 = b5[268] + b5[269]  # \begin{function}[Exp,pTF]{\token_if_other:N}
# Need to split a prose line to compensate
def split_one(b, exclude_idx):
    candidates = []
    for j, l in enumerate(b):
        if j in exclude_idx: continue
        if is_prose(l) and len(l) > 15:
            candidates.append((len(l), j))
    candidates.sort(reverse=True)
    if not candidates: return b, False
    _, sj = candidates[0]
    text = b[sj]
    mid = len(text)//2
    best = -1
    for off in range(0, len(text)):
        for pos in (mid-off, mid+off):
            if 0 <= pos < len(text) and text[pos] in '，。；、':
                best = pos+1; break
        if best > 0: break
    if best < 0: return b, False
    b = b[:sj] + [text[:best], text[best:]] + b[sj+1:]
    return b, True

# Do these fixes in reverse order to preserve indices
fixes2 = [268, 229, 219]
for idx in fixes2:
    merged = b5[idx] + b5[idx+1]
    new = b5[:idx] + [merged] + b5[idx+2:]
    new, ok = split_one(new, {idx, idx+1})
    print(f'seg 5 line {idx}: merged, split_ok={ok}, new len {len(new)}')
    b5 = new

blocks[5] = b5

# Fix seg 52 line 11: URL split
b52 = blocks[52]
merged_url = b52[11] + b52[12]  # ^^A 见 http://...comp.te + xt.tex/...
new52 = b52[:11] + [merged_url] + b52[13:]
new52, ok = split_one(new52, {11, 12})
print(f'seg 52 line 11: merged URL, split_ok={ok}, new len {len(new52)}')
blocks[52] = new52

# Write out
out = []
for n in order:
    out.append(f'###SEG {n:04d}###')
    out.extend(blocks[n])
p.write_text('\n'.join(out), encoding='utf-8', newline='')
print('done')

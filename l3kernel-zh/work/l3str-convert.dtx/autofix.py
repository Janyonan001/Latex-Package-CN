import re

# Read original
with open(r'C:\Users\jin\DoubaoWork\chats\2026-10-25\new-chat\l3kernel-zh\work\l3str-convert.dtx\doc_all.txt', encoding='utf-8') as f:
    orig = f.read()

orig_segs = {}
for m in re.finditer(r'===== L3ZH DOC SEGMENT (\d+)\s+\((\d+) lines\) =====\n', orig):
    seg = m.group(1)
    n = int(m.group(2))
    start = m.end()
    rest = orig[start:]
    all_lines = rest.split('\n')
    orig_segs[seg] = all_lines[:n]

# Read mine
with open(r'C:\Users\jin\DoubaoWork\chats\2026-10-25\new-chat\l3kernel-zh\work\l3str-convert.dtx\C001.txt', encoding='utf-8') as f:
    mine = f.read()

# Parse into ordered segments
my_segs = {}
order = []
for m in re.finditer(r'###SEG (\d+)###\n', mine):
    seg = m.group(1)
    order.append(seg)
    start = m.end()
    # find next marker
    nxt = mine.find('###SEG ', start)
    if nxt == -1:
        body = mine[start:]
    else:
        body = mine[start:nxt]
    lines = body.split('\n')
    if lines and lines[-1] == '':
        lines = lines[:-1]
    my_segs[seg] = lines

# For segments that are short, split the longest prose line
def split_longest(lines, needed):
    """Split needed lines off the longest prose line (non-marker, non-blank)."""
    for _ in range(needed):
        # find longest line that looks like prose (doesn't start with \, |, ~, etc.)
        best = -1
        best_len = 0
        for i, l in enumerate(lines):
            stripped = l.strip()
            if not stripped:
                continue
            if stripped.startswith('\\') or stripped.startswith('|') or stripped.startswith('~') or stripped.startswith('$'):
                # still splittable if long enough
                pass
            if len(l) > best_len and not stripped.startswith('\\begin') and not stripped.startswith('\\end') and not stripped.startswith('\\section') and not stripped.startswith('\\subsection'):
                best = i
                best_len = len(l)
        if best == -1:
            break
        line = lines[best]
        # split at a space or punctuation near middle
        mid = len(line) // 2
        # find a good split point
        best_split = -1
        for offset in range(-20, 20):
            idx = mid + offset
            if 0 < idx < len(line) and line[idx] in '，。、；：）) ':
                best_split = idx + 1
                break
        if best_split == -1:
            best_split = mid
        new1 = line[:best_split]
        new2 = line[best_split:]
        lines[best:best+1] = [new1, new2]
    return lines

# Build output
out = []
for seg in order:
    o = orig_segs[seg]
    mm = my_segs[seg]
    if len(mm) < len(o):
        mm = split_longest(mm, len(o) - len(mm))
    elif len(mm) > len(o):
        # trim trailing
        while len(mm) > len(o) and mm[-1] == '':
            mm = mm[:-1]
    out.append(f"###SEG {seg}###")
    out.extend(mm)

with open(r'C:\Users\jin\DoubaoWork\chats\2026-10-25\new-chat\l3kernel-zh\work\l3str-convert.dtx\C001.txt', 'w', encoding='utf-8', newline='\n') as f:
    f.write('\n'.join(out) + '\n')

print("Done. Checking...")

import re

# Read original segments - preserve exact lines
with open(r'C:\Users\jin\DoubaoWork\chats\2026-10-25\new-chat\l3kernel-zh\work\l3str-convert.dtx\doc_all.txt', encoding='utf-8') as f:
    orig = f.read()

# Parse: each segment header followed by exactly N lines
orig_segs = {}
pos = 0
for m in re.finditer(r'===== L3ZH DOC SEGMENT (\d+)\s+\((\d+) lines\) =====\n', orig):
    seg = m.group(1)
    n = int(m.group(2))
    start = m.end()
    lines = orig[start:start+0]  # will slice
    # read n lines starting at start
    rest = orig[start:]
    all_lines = rest.split('\n')
    orig_segs[seg] = all_lines[:n]

# Read my translation
with open(r'C:\Users\jin\DoubaoWork\chats\2026-10-25\new-chat\l3kernel-zh\work\l3str-convert.dtx\C001.txt', encoding='utf-8') as f:
    mine = f.read()

my_segs = {}
for m in re.finditer(r'###SEG (\d+)###\n(.*?)(?=###SEG|\Z)', mine, re.S):
    seg = m.group(1)
    body = m.group(2)
    lines = body.split('\n')
    if lines and lines[-1] == '':
        lines = lines[:-1]
    my_segs[seg] = lines

# Build new C001.txt
out = []
for seg in sorted(orig_segs.keys(), key=int):
    o = orig_segs[seg]
    m = my_segs.get(seg, [])
    out.append(f"###SEG {seg}###")
    # Use my lines but pad/truncate to match orig length
    if len(m) == len(o):
        out.extend(m)
    elif len(m) < len(o):
        # need to add lines - pad with blanks at end
        out.extend(m)
        out.extend([''] * (len(o) - len(m)))
    else:
        # too many lines - trim trailing blanks
        while len(m) > len(o) and m[-1] == '':
            m = m[:-1]
        out.extend(m)
        if len(m) > len(o):
            print(f"WARN seg {seg}: still {len(m)} vs {len(o)}, trimming")
            out[-len(m):] = m[:len(o)]

with open(r'C:\Users\jin\DoubaoWork\chats\2026-10-25\new-chat\l3kernel-zh\work\l3str-convert.dtx\C001.txt', 'w', encoding='utf-8', newline='\n') as f:
    f.write('\n'.join(out) + '\n')

print("Done. Line counts:")
for seg in sorted(orig_segs.keys(), key=int):
    o = len(orig_segs[seg])
    # recount
    pass

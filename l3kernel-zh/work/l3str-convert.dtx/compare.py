import re

# Read original segments
with open(r'C:\Users\jin\DoubaoWork\chats\2026-10-25\new-chat\l3kernel-zh\work\l3str-convert.dtx\doc_all.txt', encoding='utf-8') as f:
    orig = f.read()

# Parse original segments
orig_segs = {}
for m in re.finditer(r'===== L3ZH DOC SEGMENT (\d+)\s+\((\d+) lines\) =====\n(.*?)(?===== L3ZH DOC SEGMENT|\Z)', orig, re.S):
    seg = m.group(1)
    n = int(m.group(2))
    body = m.group(3)
    lines = body.split('\n')
    if lines and lines[-1] == '':
        lines = lines[:-1]
    orig_segs[seg] = lines

# Read my translation
with open(r'C:\Users\jin\DoubaoWork\chats\2026-10-25\new-chat\l3kernel-zh\work\l3str-convert.dtx\C001.txt', encoding='utf-8') as f:
    mine = f.read()

# Parse my segments
my_segs = {}
for m in re.finditer(r'###SEG (\d+)###\n(.*?)(?=###SEG|\Z)', mine, re.S):
    seg = m.group(1)
    body = m.group(2)
    lines = body.split('\n')
    if lines and lines[-1] == '':
        lines = lines[:-1]
    my_segs[seg] = lines

for seg in sorted(orig_segs.keys()):
    o = orig_segs[seg]
    m = my_segs.get(seg, [])
    if len(o) != len(m):
        print(f"SEG {seg}: orig={len(o)} mine={len(m)} diff={len(m)-len(o):+d}")
        # show last few lines of orig and mine
        print(f"  orig last 3: {o[-3:]}")
        print(f"  mine last 3: {m[-3:]}")

import re

# Read original segments - preserve exact line counts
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

# For each segment, compare and report
for seg in sorted(orig_segs.keys(), key=int):
    o = orig_segs[seg]
    mm = my_segs.get(seg, [])
    if len(o) != len(mm):
        print(f"SEG {seg}: orig={len(o)} mine={len(mm)} diff={len(mm)-len(o):+d}")

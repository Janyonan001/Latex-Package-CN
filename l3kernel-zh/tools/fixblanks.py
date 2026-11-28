import json, re, glob, os, sys
work = sys.argv[1]
# parse doc_all original segments
doc = open(os.path.join(work,'doc_all.txt'), encoding='utf-8').read()
pat = re.compile(r'^===== L3ZH DOC SEGMENT (\d{4})\s+\((\d+) lines\) =====$')
orig = {}
cur=None
for ln in doc.split('\n'):
    m=pat.match(ln)
    if m: cur=int(m.group(1)); orig[cur]=[]
    elif cur is not None: orig[cur].append(ln)
# parse part files
parts = sorted(glob.glob(os.path.join(work,'C*.txt')))
MARKER = re.compile(r'^###SEG (\d{4})###$')
segs = {}
order = []
cur=None
for p in parts:
    for ln in open(p, encoding='utf-8').read().split('\n'):
        m=MARKER.match(ln)
        if m: cur=int(m.group(1)); segs[cur]=[]; order.append((p,cur))
        elif cur is not None: segs[cur].append(ln)
# For each segment: if my last line is blank and original does NOT end with blank, drop it.
fixed=0
for n, lines in segs.items():
    o = orig[n]
    if lines and lines[-1]=='' and (not o or o[-1]!=''):
        segs[n] = lines[:-1]
        fixed+=1
print('dropped trailing blank from', fixed, 'segments')
for n in sorted(orig):
    exp=len(orig[n]); got=len(segs.get(n,[]))
    if exp!=got:
        print('SEG %04d: expected %d, got %d, diff %d' % (n,exp,got,got-exp))
# rewrite part files preserving order
from collections import OrderedDict
file_map={}
for p,n in order:
    file_map.setdefault(p,[]).append(n)
for p, ns in file_map.items():
    out=[]
    for n in ns:
        out.append('###SEG %04d###' % n)
        out.extend(segs[n])
    text='\n'.join(out)
    if not text.endswith('\n'): text+='\n'
    with open(p,'w',encoding='utf-8',newline='') as f:
        f.write(text)
print('rewritten part files')

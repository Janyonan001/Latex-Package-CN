import json, re, glob, os, sys
work = sys.argv[1]
target = int(sys.argv[2])
doc = open(os.path.join(work,'doc_all.txt'), encoding='utf-8').read()
lines = doc.split('\n')
segs = {}
cur=None
pat = re.compile(r'^===== L3ZH DOC SEGMENT (\d{4})\s+\((\d+) lines\) =====$')
for ln in lines:
    m=pat.match(ln)
    if m:
        cur=int(m.group(1)); segs[cur]=[]
    elif cur is not None:
        segs[cur].append(ln)
parts = sorted(glob.glob(os.path.join(work,'C*.txt')))
MARKER = re.compile(r'^###SEG (\d{4})###$')
segmap={}; cur=None
for p in parts:
    text=open(p,encoding='utf-8').read()
    if text.endswith('\n'): text=text[:-1]
    for ln in text.split('\n'):
        m=MARKER.match(ln)
        if m: cur=int(m.group(1)); segmap[cur]=[]
        elif cur is not None: segmap[cur].append(ln)
orig = segs[target]
mine = segmap[target]
def tag(s):
    if s.strip()=='': return 'BL'
    if s.startswith('\\begin') or s.startswith('\\end'): return 'ENV'
    if s.startswith('\\cs') or s.startswith('\\tn') or s.startswith('\\Arg') or s.startswith('\\meta'): return 'CMD'
    if s.startswith('\\item'): return 'ITM'
    return 'TXT'
# DP alignment minimizing cost: same tag =0, else 1; insertion penalty 1
n,m=len(orig),len(mine)
INF=10**9
D=[[0]*(m+1) for _ in range(n+1)]
for i in range(n+1): D[i][0]=i
for j in range(m+1): D[0][j]=j
for i in range(1,n+1):
    for j in range(1,m+1):
        same = 0 if tag(orig[i-1])==tag(mine[j-1]) else 1
        D[i][j]=min(D[i-1][j-1]+same, D[i-1][j]+1, D[i][j-1]+1)
# backtrack
i,j=n,m
ops=[]
while i>0 or j>0:
    if i>0 and j>0 and D[i][j]==D[i-1][j-1]+(0 if tag(orig[i-1])==tag(mine[j-1]) else 1):
        ops.append(('M',i-1,j-1)); i-=1; j-=1
    elif i>0 and D[i][j]==D[i-1][j]+1:
        ops.append(('D',i-1,None)); i-=1
    else:
        ops.append(('I',None,j-1)); j-=1
ops.reverse()
for kind,oi,mj in ops:
    if kind=='M':
        if tag(orig[oi])!=tag(mine[mj]):
            print('MISMATCH @o%d @m%d : [%s] %s  ||  [%s] %s' % (oi,mj,tag(orig[oi]),orig[oi],tag(mine[mj]),mine[mj]))
    elif kind=='D':
        print('ORIG-ONLY @o%d [%s] %s' % (oi,tag(orig[oi]),orig[oi]))
    else:
        print('MINE-ONLY @m%d [%s] %s' % (mj,tag(mine[mj]),mine[mj]))

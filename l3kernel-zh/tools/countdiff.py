import json, re, glob, os, sys
work = sys.argv[1]
meta = json.load(open(os.path.join(work,'segments.json'), encoding='utf-8'))
segs = [s for s in meta['segments'] if s['kind']=='doc']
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
for s in segs:
    n=s['n']
    exp=s['nlines']
    got=len(segmap.get(n,[]))
    if exp!=got:
        print('SEG %04d: expected %d, got %d, diff %d' % (n, exp, got, got-exp))

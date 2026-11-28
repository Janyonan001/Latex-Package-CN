import io, sys, os, re, difflib

work = sys.argv[1]
segs = {}
cur = None
with io.open(os.path.join(work, 'doc_all.txt'), encoding='utf-8') as f:
    for line in f:
        line = line.rstrip('\n')
        m = re.match(r'===== L3ZH DOC SEGMENT (\d+)  \((\d+) lines\) =====', line)
        if m:
            cur = m.group(1)
            segs[cur] = []
            continue
        if cur is not None:
            segs[cur].append(line)

mine = {}
for fn in sorted(os.listdir(work)):
    if fn.startswith('C') and fn.endswith('.txt'):
        with io.open(os.path.join(work, fn), encoding='utf-8') as f:
            cur = None
            for line in f:
                line = line.rstrip('\n')
                m = re.match(r'###SEG (\d+)###', line)
                if m:
                    cur = m.group(1)
                    mine[cur] = []
                    continue
                if cur is not None:
                    mine[cur].append(line)

for sid in sys.argv[2:]:
    orig = segs[sid]
    tra = mine.get(sid, [])
    print('=== SEG', sid, 'orig', len(orig), 'mine', len(tra), '===')
    sm = difflib.SequenceMatcher(a=orig, b=tra, autojunk=False)
    for tag, i1, i2, j1, j2 in sm.get_opcodes():
        if tag == 'equal':
            continue
        print('---', tag)
        for k in range(i1, i2):
            print('  O[%d]: %s' % (k, orig[k]))
        for k in range(j1, j2):
            print('  M[%d]: %s' % (k, tra[k]))

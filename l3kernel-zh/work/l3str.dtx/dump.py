import re, sys
seg = sys.argv[1]
with open(r'C:\Users\jin\DoubaoWork\chats\2026-10-25\new-chat\l3kernel-zh\work\l3str.dtx\doc_all.txt', encoding='utf-8') as f:
    txt = f.read()
pat = r'===== L3ZH DOC SEGMENT ' + seg + r'\s+\((\d+) lines\) =====\n(.*?)(?===== L3ZH DOC SEGMENT)'
m = re.search(pat, txt, re.S)
if not m:
    print('not found')
    sys.exit(1)
n = int(m.group(1))
body = m.group(2)
lines = body.split('\n')
if lines and lines[-1] == '':
    lines = lines[:-1]
print('expected:', n, 'got:', len(lines))
for i,l in enumerate(lines):
    print(i, repr(l))

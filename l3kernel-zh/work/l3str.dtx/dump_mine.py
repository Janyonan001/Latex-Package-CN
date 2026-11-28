import re, sys
seg = sys.argv[1]
with open(r'C:\Users\jin\DoubaoWork\chats\2026-10-25\new-chat\l3kernel-zh\work\l3str.dtx\C001.txt', encoding='utf-8') as f:
    txt = f.read()
pat = r'###SEG ' + seg + r'###\n(.*?)(?=###SEG)'
m = re.search(pat, txt, re.S)
if not m:
    print('not found')
    sys.exit(1)
body = m.group(1)
lines = body.split('\n')
if lines and lines[-1] == '':
    lines = lines[:-1]
print('got:', len(lines))
for i,l in enumerate(lines):
    print(i, repr(l))

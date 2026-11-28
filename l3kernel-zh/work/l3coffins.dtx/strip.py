# -*- coding: utf-8 -*-
import re, glob, os

d = r'C:\Users\jin\DoubaoWork\chats\2026-10-25\new-chat\l3kernel-zh\work\l3coffins.dtx'
for fp in sorted(glob.glob(os.path.join(d, 'C*.txt'))):
    text = open(fp, encoding='utf-8').read()
    # split into blocks: keep markers
    parts = re.split(r'(###SEG \d+###\n)', text)
    # parts: [pre, marker1, body1, marker2, body2, ...]
    out = [parts[0]]
    i = 1
    while i < len(parts):
        marker = parts[i]
        body = parts[i+1] if i+1 < len(parts) else ''
        lines = body.split('\n')
        # strip trailing empties
        while lines and lines[-1] == '':
            lines.pop()
        out.append(marker + '\n'.join(lines))
        if i+1 < len(parts):
            out.append('\n')
        i += 2
    new = ''.join(out)
    open(fp, 'w', encoding='utf-8', newline='\n').write(new)
    print('processed', fp)

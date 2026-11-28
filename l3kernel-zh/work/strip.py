# -*- coding: utf-8 -*-
import re, glob, os, sys

d = sys.argv[1]
for fp in sorted(glob.glob(os.path.join(d, 'C*.txt'))):
    text = open(fp, encoding='utf-8').read()
    parts = re.split(r'(###SEG \d+###\n)', text)
    out = [parts[0]]
    i = 1
    while i < len(parts):
        marker = parts[i]
        body = parts[i+1] if i+1 < len(parts) else ''
        lines = body.split('\n')
        while lines and lines[-1] == '':
            lines.pop()
        out.append(marker + '\n'.join(lines))
        if i+1 < len(parts):
            out.append('\n')
        i += 2
    new = ''.join(out)
    open(fp, 'w', encoding='utf-8', newline='\n').write(new)
    print('processed', fp)

#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# 还原 zh l3regex.dtx 中注释/文档段的 \_ 为 _（原文 0 处 \_，全部为翻译引入）。
# 代码段（\begin{macrocode}...\end{macrocode}）内的 \_ 是真实控制序列名（如 \__kernel_int_sep:），绝不动。
import io
import sys

path = r'C:\Users\jin\DoubaoWork\chats\2026-10-25\new-chat\l3kernel-zh\l3regex.dtx'
lines = io.open(path, encoding='utf-8').read().splitlines()

in_code = False
changed = 0
out = []
for i, l in enumerate(lines):
    if '\\begin{macrocode}' in l:
        in_code = True
    if '\\end{macrocode}' in l:
        in_code = False
        out.append(l)
        continue
    if in_code:
        out.append(l)
        continue
    if '\\_' in l:
        new = l.replace('\\_', '_')
        changed += 1
        print('L%5d changed: %s' % (i + 1, l[:90]))
        print('        ->   %s' % new[:90])
        out.append(new)
    else:
        out.append(l)

if '--write' in sys.argv:
    with io.open(path, 'w', encoding='utf-8', newline='\n') as f:
        f.write('\n'.join(out) + '\n')
    print('written; changed lines:', changed)
else:
    print('DRY RUN; changed lines:', changed, '(pass --write to apply)')

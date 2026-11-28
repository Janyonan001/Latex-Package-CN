#!/usr/bin/env python3
# -*- coding: utf-8 -*-
import io, os, re

base = r'C:\Users\jin\DoubaoWork\chats\2026-10-25\new-chat\l3kernel-zh'
titles = []
for fn in sorted(os.listdir(base)):
    if not fn.endswith('.dtx'):
        continue
    lines = io.open(os.path.join(base, fn), encoding='utf-8').read().splitlines()
    for i, l in enumerate(lines):
        if '\\title{' in l or ('\\title' in l and '^^A' in l):
            # collect the title block: from \title{^^A to closing %}
            titles.append((fn, i + 1, l.strip()))
print('--- \\title blocks ---')
for fn, ln, l in titles:
    lines = io.open(os.path.join(base, fn), encoding='utf-8').read().splitlines()
    print('%s:%d %s' % (fn, ln, l.strip()[:40]))
    for j in range(ln, min(ln + 4, len(lines))):
        inner = lines[j].lstrip('% ')
        if not inner.strip() or inner.startswith('}') or '\\title' in inner:
            break
        print('      -> %d: %s' % (j + 1, inner.strip()[:100]))

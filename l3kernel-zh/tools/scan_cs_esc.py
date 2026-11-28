#!/usr/bin/env python3
# -*- coding: utf-8 -*-
import io, os, re

base = r'C:\Users\jin\DoubaoWork\chats\2026-10-25\new-chat\l3kernel-zh'
# find \cs{ ... } spans containing the literal two-char sequence backslash+underscore
cs_re = re.compile(r'\\cs\{[^{}]*\}')
allhits = []
for fn in sorted(os.listdir(base)):
    if not fn.endswith('.dtx'):
        continue
    lines = io.open(os.path.join(base, fn), encoding='utf-8').read().splitlines()
    for i, l in enumerate(lines):
        for m in cs_re.finditer(l):
            span = m.group(0)
            if '\\_' in span:
                allhits.append((fn, i + 1, span))
print('--- \\cs{...\\_...} hits:', len(allhits))
for fn, ln, span in allhits:
    print('%s:%d %s' % (fn, ln, span))

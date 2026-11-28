#!/usr/bin/env python3
# -*- coding: utf-8 -*-
import os
import re

BASE = r'C:\Users\jin\DoubaoWork\chats\2026-10-25\new-chat\l3kernel-zh'

verb_re = re.compile(r'\\verb\*?([^a-zA-Z])')
hits = []
for fn in sorted(os.listdir(BASE)):
    if not fn.endswith('.dtx'):
        continue
    lines = open(os.path.join(BASE, fn), encoding='utf-8').read().splitlines()
    for i, ln in enumerate(lines):
        body = ln[1:] if ln.startswith('%') else ln
        m = verb_re.search(body)
        if not m:
            continue
        d = m.group(1)
        after = body[m.end():]
        # count the delimiter in the rest of the line (verb content runs to next delimiter)
        n = after.count(d)
        if n < 1:
            hits.append((fn, i + 1, 'unclosed verb sep=%r: %r' % (d, body[-70:])))
        # also: the delimiter may be the LAST char on the line -> verb content starts next line
        if after.rstrip().endswith(d):
            hits.append((fn, i + 1, 'verb sep at EOL sep=%r: %r' % (d, body[-70:])))
for fn, ln, msg in hits:
    print('%s:%d %s' % (fn, ln, msg))
print('done, total hits:', len(hits))

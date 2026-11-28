#!/usr/bin/env python3
# -*- coding: utf-8 -*-
import re
import os

log = open(r'C:\Users\jin\DoubaoWork\chats\2026-10-25\new-chat\l3kernel-zh\source3-zh.log',
           encoding='utf-8', errors='replace').read().splitlines()

cur = 'PREAMBLE'
errors = []
i = 0
while i < len(log):
    line = log[i]
    m = re.search(r'\(\./([A-Za-z0-9_\-]+\.(?:dtx|tex))', line)
    if m:
        cur = m.group(1)
    if line.startswith('!'):
        err = line
        detail = []
        j = i + 1
        while j < len(log) and not log[j].startswith('!') and not re.match(r'^\s*\[\d', log[j]) and len(detail) < 6:
            if log[j].strip():
                detail.append(log[j].strip()[:130])
            j += 1
        errors.append((cur, err, detail))
        i = j
    else:
        i += 1

print('total errors:', len(errors))
for idx, (cur, err, detail) in enumerate(errors, 1):
    print('\n[%d] %s  <<< %s' % (idx, err, cur))
    for d in detail:
        print('     |', d)

#!/usr/bin/env python3
# -*- coding: utf-8 -*-
import os
import importlib.util

BASE = r'C:\Users\jin\DoubaoWork\chats\2026-10-25\new-chat\l3kernel-zh'
SRC = r'F:\l3kernel'
spec = importlib.util.spec_from_file_location('l3split', os.path.join(BASE, 'tools', 'l3split.py'))
mod = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mod)

n = 'l3seq.dtx'
o = open(os.path.join(SRC, n), encoding='utf-8').read().splitlines(keepends=True)
z = open(os.path.join(BASE, n), encoding='utf-8').read().splitlines(keepends=True)
oseg, _ = mod.split_lines(o)
zseg, _ = mod.split_lines(z)
odoc = [''.join(s['lines']) for s in oseg if s['kind'] == 'doc']
zdoc = [''.join(s['lines']) for s in zseg if s['kind'] == 'doc']
print('doc segs: orig=%d zh=%d' % (len(odoc), len(zdoc)))
for k in [0, 1, 3, 7, 46, 63]:
    if k >= len(odoc):
        print('seg %d out of range' % k)
        continue
    ol = odoc[k].splitlines()
    zl = zdoc[k].splitlines()
    print('seg %d: lines orig=%d zh=%d' % (k, len(ol), len(zl)))
    for j in range(min(len(ol), len(zl))):
        oc = ol[j].count('|')
        zc = zl[j].count('|')
        if zc % 2 == 1 and oc % 2 == 0:
            print('  BROKEN seg %d line %d: orig %d |, zh %d |: %r' % (k, j + 1, oc, zc, zl[j][:100]))

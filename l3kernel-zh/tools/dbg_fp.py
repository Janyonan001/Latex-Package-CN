#!/usr/bin/env python3
# -*- coding: utf-8 -*-
import os
import importlib.util

BASE = r'C:\Users\jin\DoubaoWork\chats\2026-10-25\new-chat\l3kernel-zh'
SRC = r'F:\l3kernel'
spec = importlib.util.spec_from_file_location('l3split', os.path.join(BASE, 'tools', 'l3split.py'))
mod = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mod)

def segs(path):
    lines = open(path, encoding='utf-8').read().splitlines(keepends=True)
    s, _ = mod.split_lines(lines)
    return [''.join(x['lines']) for x in s if x['kind'] == 'doc']

odoc = segs(os.path.join(SRC, 'l3fp.dtx'))[4].splitlines()
zdoc = segs(os.path.join(BASE, 'l3fp.dtx'))[4].splitlines()
print('l3fp seg4: raw orig lines 78-110')
for i in range(78, 111):
    print('O%03d|%s' % (i + 1, odoc[i].rstrip('\n')))
print()
print('l3fp seg4: raw zh lines 78-110')
for i in range(78, 111):
    print('Z%03d|%s' % (i + 1, zdoc[i].rstrip('\n')))

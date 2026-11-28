#!/usr/bin/env python3
# -*- coding: utf-8 -*-
import os
import importlib.util
import re

BASE = r'C:\Users\jin\DoubaoWork\chats\2026-10-25\new-chat\l3kernel-zh'
SRC = r'F:\l3kernel'
spec = importlib.util.spec_from_file_location('l3split', os.path.join(BASE, 'tools', 'l3split.py'))
mod = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mod)

def segs(path):
    lines = open(path, encoding='utf-8').read().splitlines(keepends=True)
    s, _ = mod.split_lines(lines)
    return [''.join(x['lines']) for x in s if x['kind'] == 'doc']

def blocks(doc):
    """return list of function-block name-args in order"""
    out = []
    lines = doc.splitlines()
    i = 0
    while i < len(lines):
        m = re.search(r'\\begin\{function\}(\[[^\]]*\])?', lines[i])
        if m:
            rest = lines[i][m.end():]
            arg = None
            if '{' in rest:
                arg = rest.split('{', 1)[1].strip()
                # may span to next lines
                j = i
                while arg and not arg.endswith('}'):
                    j += 1
                    arg += ' ' + lines[j].strip()
                if arg:
                    arg = arg.rstrip('}')
            else:
                # arg on following line(s)
                j = i + 1
                arg = ''
                while j < len(lines) and not arg.endswith('}'):
                    arg += ' ' + lines[j].strip()
                    j += 1
            out.append((i + 1, arg.strip()[:60] if arg else '?'))
            i = j if 'j' in dir() else i
            i += 1
            continue
        i += 1
    return out

for fn, k in (('l3fp.dtx', 4),):
    odoc = segs(os.path.join(SRC, fn))
    zdoc = segs(os.path.join(BASE, fn))
    print('--- %s seg %d orig (%d blocks)' % (fn, k, sum(1 for l in odoc[k].splitlines() if '\\begin{function}' in l)))
    for ln, nm in blocks(odoc[k]):
        print('  O L%-4d %s' % (ln, nm))
    print('--- zh (%d blocks)' % sum(1 for l in zdoc[k].splitlines() if '\\begin{function}' in l))
    for ln, nm in blocks(zdoc[k]):
        print('  Z L%-4d %s' % (ln, nm))

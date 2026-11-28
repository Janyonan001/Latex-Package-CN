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

# l3fp seg4: list function blocks in orig vs zh
odoc = segs(os.path.join(SRC, 'l3fp.dtx'))
zdoc = segs(os.path.join(BASE, 'l3fp.dtx'))
print('=== l3fp seg4: begin{function} blocks ===')
for tag, doc in (('O', odoc[4]), ('Z', zdoc[4])):
    print('-- %s:' % tag)
    for ln in doc.splitlines():
        m = re.search(r'\\begin\{function\}(\[[^\]]*\])?\{([^}]*)\}', ln)
        if m:
            print('   ', ln.strip()[:120])
print()
print('=== l3token seg5: begin{variable} blocks ===')
odoc = segs(os.path.join(SRC, 'l3token.dtx'))
zdoc = segs(os.path.join(BASE, 'l3token.dtx'))
for tag, doc in (('O', odoc[5]), ('Z', zdoc[5])):
    print('-- %s:' % tag)
    for ln in doc.splitlines():
        m = re.search(r'\\begin\{variable\}(\[[^\]]*\])?\{([^}]*)\}', ln)
        if m:
            print('   ', ln.strip()[:120])
print()
print('=== l3seq seg7: function begin/end stack diff ===')
odoc = segs(os.path.join(SRC, 'l3seq.dtx'))
zdoc = segs(os.path.join(BASE, 'l3seq.dtx'))
for tag, doc in (('O', odoc[7]), ('Z', zdoc[7])):
    names = []
    for ln in doc.splitlines():
        m = re.search(r'\\begin\{function\}(\[[^\]]*\])?\{([^}]*)\}', ln)
        if m:
            names.append('B:' + m.group(2).strip()[:40])
        m = re.search(r'\\end\{function\}', ln)
        if m and names:
            names.append('E:' + names[-1][2:])
    print('-- %s count=%d' % (tag, len(names)))
    print('   ', names)
print()
print('=== l3seq seg1: header lines orig (1-31) ===')
for i, ln in enumerate(odoc[1].splitlines()[:31], 1):
    print('O%02d %s' % (i, ln.strip()))
print()
print('=== l3seq seg63 / l3prop seg38: macro env lines ===')
for fn, k in (('l3seq.dtx', 63), ('l3prop.dtx', 38)):
    odoc = segs(os.path.join(SRC, fn))
    zdoc = segs(os.path.join(BASE, fn))
    print('-- %s seg %d' % (fn, k))
    for tag, doc in (('O', odoc[k]), ('Z', zdoc[k])):
        envs = [(i + 1, ln.strip()) for i, ln in enumerate(doc.splitlines())
                if 'macro' in ln and ('begin' in ln or 'end' in ln)]
        print('  %s:' % tag)
        for i, ln in envs:
            print('    L%d %s' % (i, ln))

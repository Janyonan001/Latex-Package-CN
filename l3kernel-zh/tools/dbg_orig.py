#!/usr/bin/env python3
# -*- coding: utf-8 -*-
import os
import importlib.util

BASE = r'C:\Users\jin\DoubaoWork\chats\2026-10-25\new-chat\l3kernel-zh'
SRC = r'F:\l3kernel'
spec = importlib.util.spec_from_file_location('l3split', os.path.join(BASE, 'tools', 'l3split.py'))
mod = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mod)

targets = {
    'l3fp.dtx': [(4, None), (6, [111])],
    'l3keys.dtx': [(13, [176, 185])],
    'l3prop.dtx': [(38, None)],
    'l3seq.dtx': [(1, None), (3, [1, 2]), (7, [226, 227]), (46, [16, 17]), (63, None)],
    'l3token.dtx': [(5, [778]), (52, [51, 52])],
}

def segs(path):
    lines = open(path, encoding='utf-8').read().splitlines(keepends=True)
    s, _ = mod.split_lines(lines)
    return [''.join(x['lines']) for x in s if x['kind'] == 'doc']

for fn, spots in targets.items():
    odoc = segs(os.path.join(SRC, fn))
    zdoc = segs(os.path.join(BASE, fn))
    print('==== %s (orig segs %d, zh segs %d)' % (fn, len(odoc), len(zdoc)))
    for k, lines in spots:
        ol = odoc[k].splitlines()
        zl = zdoc[k].splitlines()
        print('-- seg %d orig lines=%d zh lines=%d' % (k, len(ol), len(zl)))
        if lines is None:
            lo, hi = 0, len(ol)
        else:
            lo, hi = lines[0] - 1, lines[-1]
        lo = max(lo - 2, 0)
        hi = min(hi + 2, min(len(ol), len(zl)))
        for j in range(lo, hi):
            o = ol[j].rstrip('\n')
            z = zl[j].rstrip('\n')
            same = 'SAME' if o == z else ('O:' + o + '  ||  Z:' + z)
            print('   L%d %s' % (j + 1, same))

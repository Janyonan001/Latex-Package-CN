#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Independent verification that l3split's marker detection is complete:
compare raw-text regex counts of macrocode/verbatim markers against the
markers.txt records produced by the splitter."""
import glob
import os
import re
import json
import sys

BASE = r'C:\Users\jin\DoubaoWork\chats\2026-10-25\new-chat\l3kernel-zh'
WORK = os.path.join(BASE, 'work')

BEG_M = re.compile(r'^%\s*\\begin\{macrocode\}\s*$', re.M)
END_M = re.compile(r'^%\s*\\end\{macrocode\}\s*$', re.M)
BEG_V = re.compile(r'^%\s*\\begin\{verbatim\}\s*$', re.M)
END_V = re.compile(r'^%\s*\\end\{verbatim\}\s*$', re.M)

bad = []
tot_exp = tot_got = 0
count = 0
for w in sorted(glob.glob(os.path.join(WORK, '*.dtx'))):
    meta = json.load(open(os.path.join(w, 'segments.json'), encoding='utf-8'))
    raw = open(meta['source_path'], encoding='utf-8').read()
    exp = (len(BEG_M.findall(raw)), len(END_M.findall(raw)),
           len(BEG_V.findall(raw)), len(END_V.findall(raw)))
    markers = open(os.path.join(w, 'markers.txt'), encoding='utf-8').read()
    got = (markers.count('begin-macrocode'), markers.count('end-macrocode'),
           markers.count('begin-verbatim'), markers.count('end-verbatim'))
    tot_exp += sum(exp)
    tot_got += sum(got)
    count += 1
    if exp != got:
        bad.append((os.path.basename(w), exp, got))

print('files checked:', count)
print('expected marker events:', tot_exp, '| detected:', tot_got)
if bad:
    print('MISMATCHES:')
    for b in bad:
        print(' ', b)
    sys.exit(1)
print('ALL MARKER DETECTIONS CORRECT')

#!/usr/bin/env python3
# -*- coding: utf-8 -*-
import os
import re

BASE = r'C:\Users\jin\DoubaoWork\chats\2026-10-25\new-chat\l3kernel-zh'
CJK = r'\u4e00-\u9fff\u3000-\u303f\uff00-\uffef'

pat_meta_tail = re.compile(r'\\m(?:eta)?$')            # line ends with \m \me \met \meta
pat_meta_head = re.compile(r'^eta\b')                  # next line starts with eta{...
pat_ut = re.compile('\\\\UnitTested[' + CJK + ']')     # \UnitTested directly followed by CJK
pat_br = re.compile(r'\\begin\{function\}\s*\[[a-zA-Z ]$')  # begin{function}[p / [up split
pat_bs = re.compile(r'\\begin\{syntax\}$')
pat_tt = re.compile(r'\\`\\texttt$')                   # line ends with \`\texttt
# lines ending with a backslash + letters that look like partial \meta/\texttt/\Arg
pat_partial = re.compile(r'\\[a-zA-Z]+$')

for fn in sorted(os.listdir(BASE)):
    if not fn.endswith('.dtx'):
        continue
    lines = open(os.path.join(BASE, fn), encoding='utf-8').read().splitlines()
    hits = []
    for i, ln in enumerate(lines):
        body = ln[1:] if ln.startswith('%') else ln  # strip the % prefix for scanning
        if pat_meta_tail.search(body) and not body.endswith('\\meta '):
            hits.append((i + 1, 'meta-tail: %r' % body[-40:]))
        if pat_ut.search(body):
            hits.append((i + 1, 'UT+CJK: %r' % body[-60:]))
        if re.search(r'\\begin\{function\}\s*\[[^\]\n]*$', body) and ']' not in body:
            hits.append((i + 1, 'fun-key-open: %r' % body[-60:]))
        if body.endswith('\\`\\texttt') or body.endswith('\\`\\texttt '):
            hits.append((i + 1, 'bt-split: %r' % body[-60:]))
        if re.search(r'\\begin\{macro\}\s*\{$', body):
            hits.append((i + 1, 'macro-brace-open: %r' % body[-60:]))
        if re.search(r'\\begin\{variable\}\s*\{$', body):
            hits.append((i + 1, 'var-brace-open: %r' % body[-60:]))
        # $ imbalance per line pair: a line ending with $ while next line starts with text (no $)
    if hits:
        print('== %s' % fn)
        for ln, msg in hits:
            print('   %d %s' % (ln, msg))
print('scan done')

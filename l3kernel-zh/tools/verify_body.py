#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Verify that source3body-zh.tex preserves all TeX structural lines
byte-identically from the original source3body.tex."""
import re

orig = open(r'F:\l3kernel\source3body.tex', encoding='utf-8').read()
zh = open(r'C:\Users\jin\DoubaoWork\chats\2026-10-25\new-chat\l3kernel-zh\source3body-zh.tex', encoding='utf-8').read()

m = re.search(r'\\makeatletter.*?\\makeatother', orig, re.S)
block = m.group(0)
zh_m = re.search(r'\\makeatletter.*?\\makeatother', zh, re.S)
zh_block = zh_m.group(0) if zh_m else ''

# compare only non-comment code lines inside the block
orig_code_lines = [ln for ln in block.split('\n') if ln.strip() and not ln.lstrip().startswith('%')]
zh_code_lines = [ln for ln in zh_block.split('\n') if ln.strip() and not ln.lstrip().startswith('%')]
same = (orig_code_lines == zh_code_lines)
print('makeat block code lines identical:', same)
if not same:
    for a, b in zip(orig_code_lines, zh_code_lines):
        if a != b:
            print('  DIFF  orig:', repr(a[:80]))
            print('        zh  :', repr(b[:80]))

# every \DocInput line must appear identically in zh
docinputs = re.findall(r'\\DocInput\{[^}]+\}', orig)
missing = [d for d in docinputs if d not in zh]
print('DocInput lines:', len(docinputs), 'missing:', missing)

for cmd in ['\\part{', '\\section{', '\\subsection{', '\\paragraph{',
            '\\chapter{', '\\begin{description}', '\\end{description}',
            '\\begin{abstract}', '\\end{abstract}', '\\tableofcontents',
            '\\DisableImplementation', '\\ExplSyntaxOn', '\\ExplSyntaxOff',
            '\\endinput', '\\clist_gput_right:Nn', '\\pagenumbering{arabic}',
            '\\numberwithin{section}{chapter}', '\\newcounter {chapter}',
            '\\def\\partname', '\\newcommand\\chaptername',
            '\\newif\\ifinterface', '\\pagenumbering{roman}']:
    oc = len(re.findall(re.escape(cmd), orig))
    zc = len(re.findall(re.escape(cmd), zh))
    if oc != zc:
        print('COUNT DIFF', cmd, oc, zc)
print('count checks done')
print('orig lines:', orig.count('\n') + 1, '| zh lines:', zh.count('\n') + 1)

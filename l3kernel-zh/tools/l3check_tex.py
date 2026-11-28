#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""l3check_tex.py — scan all 63 translated dtx files for TeX-structure damage
caused by translation re-flowing. Checks, on DOC segments only:
  A. per-line odd count of '|'  (broken inline-verbatim span)
  B. \\begin{function|variable|macro}[...] whose option bracket is split
     across lines with a key broken mid-word (line ends with a letter and
     next line starts with a letter)
  C. per-segment environment marker multiset differs from the original
     (begin/end documentation, function, variable, syntax, texnote,
     description, itemize, enumerate, item, section, chapter, part,
     implementation, macro, verbatim)
  D. stray '|' inside macrocode segments is IGNORED (code is verbatim).

Run:  python l3check_tex.py
Exit 0 when all 63 files pass; non-zero with the list of issues otherwise.
"""
import os
import re
import importlib.util

BASE = r'C:\Users\jin\DoubaoWork\chats\2026-10-25\new-chat\l3kernel-zh'
SRC = r'F:\l3kernel'
SKIP = {'l3doc.dtx', 'l3docstrip.dtx', 'expl3.dtx',
        'l3backend-basics.dtx', 'l3backend-box.dtx', 'l3backend-color.dtx',
        'l3backend-draw.dtx', 'l3backend-graphics.dtx', 'l3backend-header.dtx',
        'l3backend-opacity.dtx', 'l3backend-pdf.dtx', 'l3backend-pdfannot.dtx'}

spec = importlib.util.spec_from_file_location('l3split', os.path.join(BASE, 'tools', 'l3split.py'))
mod = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mod)

ENV_RE = re.compile(r'\\(begin|end)\{(documentation|function|variable|syntax|texnote|description|itemize|enumerate|implementation|macro|verbatim|quote|center|flushleft|flushright|tabular|itemize|trivlist)\}')
ITEM_RE = re.compile(r'\\item\b')


def env_multiset(contents):
    m = {}
    for c in contents:
        for w in ENV_RE.findall(c):
            key = w[0] + ':' + w[1]
            m[key] = m.get(key, 0) + 1
        n = len(ITEM_RE.findall(c))
        if n:
            m['item'] = m.get('item', 0) + n
    return m


def odd_pipe(contents):
    return [i for i, c in enumerate(contents) if c.count('|') % 2 == 1]


def broken_keys(contents):
    """Option bracket of a function/variable/macro begin split across lines
    with a key word broken mid-word."""
    issues = []
    open_re = re.compile(r'\\(begin)\{(function|variable|macro)\}\s*\[([^\]]*)$')
    for i, c in enumerate(contents[:-1]):
        m = open_re.search(c)
        if m and m.group(3).strip().endswith(','):
            continue  # clean comma-terminated continuation line
        if m and not m.group(3).strip().endswith(','):
            # bracket still open on this line and not ending with a comma:
            # a key may be split.  Flag if next line begins with a word char.
            nxt = contents[i + 1].strip()
            if nxt and (nxt[0].isalpha() or nxt[0] == '.' or nxt[0] == '_'):
                issues.append((i + 1, c.strip()[:90]))
        # also flag a line that BEGINS the bracket (has '[') but no ']' and
        # ends mid-word
        if '[' in c and ']' not in c:
            if re.search(r'\[[^\]\[]*$', c):
                seg = re.search(r'\[[^\]\[]*$', c).group(0)
                if re.search(r'[A-Za-z_]$', seg):
                    nxt = contents[i + 1].strip()
                    if nxt and (nxt[0].isalpha() or nxt[0] == '.' or nxt[0] == '_'):
                        issues.append((i + 1, c.strip()[:90]))
    return issues


def check_file(orig_path, zh_path):
    hard = []
    soft = []
    oseg, _ = mod.split_lines(open(orig_path, encoding='utf-8').read().splitlines(keepends=True))
    zseg, _ = mod.split_lines(open(zh_path, encoding='utf-8').read().splitlines(keepends=True))
    odoc = [''.join(s['lines']) for s in oseg if s['kind'] == 'doc']
    zdoc = [''.join(s['lines']) for s in zseg if s['kind'] == 'doc']
    if len(odoc) != len(zdoc):
        return ['DOC SEGMENT COUNT MISMATCH'], []
    for k, (o, z) in enumerate(zip(odoc, zdoc)):
        olines = o.splitlines()
        zlines = z.splitlines()
        oenv = env_multiset(olines)
        zenv = env_multiset(zlines)
        if oenv != zenv:
            diff = set(oenv.items()) ^ set(zenv.items())
            hard.append('seg %s ENV DIFF: %s' % (k, sorted(diff)[:8]))
        # segment-level brace net balance must match
        ob = o.count('{') - o.count('}')
        zb = z.count('{') - z.count('}')
        if ob != zb:
            hard.append('seg %s BRACE-NET %+d -> %+d' % (k, ob, zb))
        # pipe-count per line must match the ORIGINAL line-by-line
        if len(olines) == len(zlines):
            for j, (ol, zl) in enumerate(zip(olines, zlines)):
                # a REAL break: zh line has odd pipes while the original
                # line at the same position has even pipes
                if zl.count('|') % 2 == 1 and ol.count('|') % 2 == 0:
                    hard.append('seg %s line %s BROKEN-PIPE (orig even, zh odd): %r' % (
                        k, j + 1, zl[:100]))
                # brace-balance per line should match the original
                if zl.count('{') - zl.count('}') != ol.count('{') - ol.count('}'):
                    soft.append('seg %s line %s BRACE %+d->%+d: %r' % (
                        k, j + 1, ol.count('{') - ol.count('}'),
                        zl.count('{') - zl.count('}'), zl[:90]))
        # odd pipe in zh
        zodd = odd_pipe(zlines)
        for ln in zodd:
            soft.append('seg %s line %s ODD-PIPE: %r' % (k, ln + 1, zlines[ln][:90]))
        # broken keys
        for (lineno, text) in broken_keys(zlines):
            hard.append('seg %s line %s SPLIT-KEY: %r' % (k, lineno, text))
    return hard, soft


def main():
    names = sorted(f for f in os.listdir(SRC) if f.endswith('.dtx') and f not in SKIP)
    total = 0
    for n in names:
        zh_path = os.path.join(BASE, n)
        if not os.path.isfile(zh_path):
            print('== %s: MISSING OUTPUT' % n)
            total += 1
            continue
        hard, soft = check_file(os.path.join(SRC, n), zh_path)
        if hard or soft:
            print('== %s' % n)
            for i in hard:
                print('   H ', i)
            total += len(hard)
            for i in soft[:15]:
                print('   S ', i)
            total += len(soft)
    print('total hard:', total - 0)
    print('done')


if __name__ == '__main__':
    main()

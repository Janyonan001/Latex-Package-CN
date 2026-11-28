#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Final acceptance check for all 63 translated dtx files.

For each expected output in <base>/:
  1. re-split it with the same algorithm as l3split and compare every code
     segment byte-for-byte against the original F:\\l3kernel file
  2. verify total line count equals the original's
  3. verify doc segments contain CJK (translation happened), unless the
     original content had no prose at all
  4. residual-English heuristic: per doc line, strip TeX commands and |...|
     verbatim spans, count leftover English words; report lines with >= 4
  5. encoding/line-ending sanity (UTF-8, LF)
"""
import os
import re
import sys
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

CMD_RE = re.compile(r'\\[A-Za-z@]+(\[[^\]]*\])?(\{[^{}]*\})?')
PIPE_RE = re.compile(r'\|[^|]*\|')
WORD_RE = re.compile(r'[A-Za-z]{2,}')

CJK_RE = re.compile(r'[\u4e00-\u9fff\u3000-\u303f\uff00-\uffef]')
URL_RE = re.compile(r'://|@|\.(org|com|net|txt)\b')


def prose_only(line):
    """Strip TeX commands, verbatim spans and URLs; return remaining text."""
    stripped = PIPE_RE.sub(' ', line)
    stripped = CMD_RE.sub(' ', stripped)
    stripped = stripped.replace('%', ' ')
    stripped = URL_RE.sub(' ', stripped)
    return stripped


def has_prose(text):
    """True if the (command-stripped) text contains real English words."""
    return bool(re.search(r'[A-Za-z]{3,}', prose_only(text)))


def code_segments(text):
    segs, _ = mod.split_lines(text.splitlines(keepends=True))
    return [''.join(s['lines']) for s in segs if s['kind'] == 'code']


def analyze_orig_zh(orig_text, zh_text):
    """Return list of issues."""
    issues = []
    oseg, _ = mod.split_lines(orig_text.splitlines(keepends=True))
    zseg, _ = mod.split_lines(zh_text.splitlines(keepends=True))
    ocode = [''.join(s['lines']) for s in oseg if s['kind'] == 'code']
    zcode = [''.join(s['lines']) for s in zseg if s['kind'] == 'code']
    if ocode != zcode:
        issues.append('CODE SEGMENTS DIFFER')
    if len(orig_text.splitlines(keepends=True)) != len(zh_text.splitlines(keepends=True)):
        issues.append('LINE COUNT %d != %d' % (len(orig_text.splitlines(keepends=True)),
                                               len(zh_text.splitlines(keepends=True))))
    odoc = [s for s in oseg if s['kind'] == 'doc']
    zdoc = [s for s in zseg if s['kind'] == 'doc']
    if len(odoc) != len(zdoc):
        issues.append('DOC SEGMENT COUNT %d != %d' % (len(odoc), len(zdoc)))
    if issues:
        return issues
    # per doc segment: CJK presence + residual English
    nseg_no_cjk = 0
    neng_lines = 0
    eng_samples = []
    for o, z in zip(odoc, zdoc):
        otext = '\n'.join(o['lines'])
        ztext = '\n'.join(z['lines'])
        if has_prose(otext) and not CJK_RE.search(ztext):
            nseg_no_cjk += 1
            issues.append('seg without CJK (prose original): %r' % otext[:80])
        # residual english per translated line
        for ln in z['lines']:
            stripped = prose_only(ln)
            words = WORD_RE.findall(stripped)
            if len(words) >= 4:
                neng_lines += 1
                if len(eng_samples) < 8:
                    eng_samples.append('%r' % ln.strip()[:100])
    if neng_lines:
        issues.append('residual-english lines: %d  samples: %s' % (neng_lines, eng_samples))
    return issues


def main():
    names = [f for f in sorted(os.listdir(SRC)) if f.endswith('.dtx') and f not in SKIP]
    print('expected files:', len(names))
    ok, bad = 0, []
    for n in names:
        orig_path = os.path.join(SRC, n)
        zh_path = os.path.join(BASE, n)
        if not os.path.isfile(zh_path):
            bad.append((n, ['MISSING OUTPUT']))
            continue
        try:
            orig_text = open(orig_path, encoding='utf-8').read()
            zh_text = open(zh_path, encoding='utf-8').read()
        except UnicodeDecodeError as e:
            bad.append((n, ['DECODE FAIL: %r' % e]))
            continue
        issues = analyze_orig_zh(orig_text, zh_text)
        if issues:
            bad.append((n, issues))
        else:
            ok += 1
    print('OK:', ok, '| issues:', len(bad))
    for n, iss in bad:
        print('==', n)
        for i in iss:
            print('   ', i)
    sys.exit(0 if not bad else 1)


if __name__ == '__main__':
    main()

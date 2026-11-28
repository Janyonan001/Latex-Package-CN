#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
l3split.py — split an l3kernel .dtx into doc segments (translatable) and
code segments (kept verbatim).

Usage:
    python l3split.py <input.dtx> <workdir>

Produces inside <workdir>:
    segments.json    — ordered segment metadata (kind, n, line counts, prefixes, terminators)
    doc_all.txt      — translatable content lines of every doc segment, with
                       "===== L3ZH DOC SEGMENT %04d (N lines) =====" headers
    code.sha256      — sha256 of the concatenation of all code segments
    markers.txt      — every line that triggered a macrocode/verbatim transition
                       (for human sanity review)

Exit code 0 on success; non-zero on structural problems (imbalanced
macrocode/verbatim markers, doc line whose content starts with '%<',
etc.). Encoding assumed UTF-8 (all l3kernel dtx files verified UTF-8).
"""
import sys
import os
import json
import re
import hashlib

BEG_M = re.compile(r'^%\s*\\begin\{macrocode\}\s*$')
END_M = re.compile(r'^%\s*\\end\{macrocode\}\s*$')
BEG_V = re.compile(r'^%\s*\\begin\{verbatim\}\s*$')
END_V = re.compile(r'^%\s*\\end\{verbatim\}\s*$')


def _split_content(line):
    """Return (content_without_terminator, terminator)."""
    if line.endswith('\r\n'):
        return line[:-2], '\r\n'
    if line.endswith('\n'):
        return line[:-1], '\n'
    return line, '\n'


def extract_prefix(content):
    """Leading '%' run plus immediately following spaces/tabs -> (prefix, rest)."""
    i = 0
    n = len(content)
    while i < n and content[i] == '%':
        i += 1
    j = i
    while j < n and (content[j] == ' ' or content[j] == '\t'):
        j += 1
    return content[:j], content[j:]


def split_lines(lines):
    """Classify every line into 'code' or 'doc' segments, preserving order.

    Returns (segs, markers). markers = [(line_no, text, kind)] for every
    macrocode/verbatim transition, for sanity review.
    """
    segs = []
    cur = None
    markers = []

    def push(kind):
        nonlocal cur
        if cur is not None and cur['kind'] == kind:
            return
        if cur is not None:
            segs.append(cur)
        cur = {'kind': kind, 'lines': []}

    def close():
        nonlocal cur
        if cur is not None:
            segs.append(cur)
            cur = None

    in_macro = False
    in_verb = False
    for lineno, ln in enumerate(lines, 1):
        content, _ = _split_content(ln)
        if in_macro:
            if END_M.match(content):
                in_macro = False
                markers.append((lineno, content.strip()[:60], 'end-macrocode'))
            push('code')
            cur['lines'].append(ln)
            continue
        if BEG_M.match(content):
            in_macro = True
            markers.append((lineno, content.strip()[:60], 'begin-macrocode'))
            push('code')
            cur['lines'].append(ln)
            continue
        if in_verb:
            if END_V.match(content):
                in_verb = False
                markers.append((lineno, content.strip()[:60], 'end-verbatim'))
            push('code')
            cur['lines'].append(ln)
            continue
        if BEG_V.match(content):
            in_verb = True
            markers.append((lineno, content.strip()[:60], 'begin-verbatim'))
            push('code')
            cur['lines'].append(ln)
            continue
        if content.startswith('%'):
            if content.startswith('%<'):
                push('code')
                cur['lines'].append(ln)
                continue
            push('doc')
            cur['lines'].append(ln)
            continue
        push('code')
        cur['lines'].append(ln)
    close()
    return segs, markers


def main():
    src, work = sys.argv[1], sys.argv[2]
    if not os.path.isfile(src):
        print('ERROR: source not found:', src)
        sys.exit(2)
    os.makedirs(work, exist_ok=True)
    raw = open(src, 'rb').read()
    try:
        text = raw.decode('utf-8')
    except UnicodeDecodeError as e:
        print('ERROR: not valid UTF-8:', src, e)
        sys.exit(2)
    lines = text.splitlines(keepends=True)
    segs, markers = split_lines(lines)

    doc_segs = [s for s in segs if s['kind'] == 'doc']
    code_segs = [s for s in segs if s['kind'] == 'code']
    for i, s in enumerate(doc_segs):
        s['n'] = i
        prefixes, terms, contents = [], [], []
        for ln in s['lines']:
            content, term = _split_content(ln)
            pfx, rest = extract_prefix(content)
            prefixes.append(pfx)
            terms.append(term)
            contents.append(rest)
        s['prefixes'] = prefixes
        s['terminators'] = terms
        s['contents'] = contents

    # structural balance checks
    problems = []
    n_beg_m = sum(''.join(s['lines']).count('\\begin{macrocode}') for s in code_segs)
    n_end_m = sum(''.join(s['lines']).count('\\end{macrocode}') for s in code_segs)
    n_beg_v = sum(''.join(s['lines']).count('\\begin{verbatim}') for s in code_segs)
    n_end_v = sum(''.join(s['lines']).count('\\end{verbatim}') for s in code_segs)
    if n_beg_m != n_end_m:
        problems.append('macrocode begin/end imbalance: %d/%d' % (n_beg_m, n_end_m))
    if n_beg_v != n_end_v:
        problems.append('verbatim begin/end imbalance: %d/%d' % (n_beg_v, n_end_v))
    for s in doc_segs:
        for c in s['contents']:
            if c.startswith('%<'):
                problems.append('doc content starts with %%< — splitting error')

    meta = {
        'source': os.path.basename(src),
        'source_path': os.path.abspath(src),
        'segments': [
            {
                'kind': s['kind'],
                'n': s.get('n', -1),
                'nlines': len(s['lines']),
                'first': s['lines'][0][:48] if s['lines'] else '',
                'prefixes': s.get('prefixes'),
                'terminators': s.get('terminators'),
            }
            for s in segs
        ],
    }
    with open(os.path.join(work, 'segments.json'), 'w', encoding='utf-8') as f:
        json.dump(meta, f, ensure_ascii=False, indent=1)

    with open(os.path.join(work, 'doc_all.txt'), 'w', encoding='utf-8') as f:
        for s in doc_segs:
            f.write('===== L3ZH DOC SEGMENT %04d  (%d lines) =====\n' % (s['n'], len(s['lines'])))
            for c in s['contents']:
                f.write(c + '\n')

    code_text = ''.join(''.join(s['lines']) for s in code_segs)
    with open(os.path.join(work, 'code.sha256'), 'w') as f:
        f.write(hashlib.sha256(code_text.encode('utf-8')).hexdigest() + '\n')

    with open(os.path.join(work, 'markers.txt'), 'w', encoding='utf-8') as f:
        for lineno, mtext, mkind in markers:
            f.write('line %5d  %-16s  %s\n' % (lineno, mkind, mtext))

    total_doc = sum(len(s['lines']) for s in doc_segs)
    total_code = sum(len(s['lines']) for s in code_segs)
    if problems:
        print('PROBLEMS in %s:' % src)
        for p in problems:
            print('  -', p)
        sys.exit(1)
    print('%s: %d doc segments / %d code segments; doc lines %d, code lines %d, total %d; markers %d'
          % (os.path.basename(src), len(doc_segs), len(code_segs), total_doc, total_code,
             total_doc + total_code, len(markers)))
    return True


if __name__ == '__main__':
    main()

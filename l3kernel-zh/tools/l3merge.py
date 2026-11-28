#!/usr/bin/env python3
# -*- coding: utf-8 -*-
r"""
l3merge.py — merge the LLM-translated doc segments with the original code
segments to produce the translated .dtx, and verify structural integrity.

Usage:
    python l3merge.py <workdir> <output.dtx>

Inputs inside <workdir>:
    segments.json   — produced by l3split.py (ordered segment metadata)
    C001.txt ...    — translated content, written as chunk part files. Each
                      part contains one or more blocks of the form:

                          ###SEG 0007###
                          <translated content lines for doc segment 7, one per line>

                      A segment may span parts, but the ###SEG header must
                      appear before its lines; every doc segment must appear
                      exactly once (any order). The translated lines are
                      content lines only (no '%' prefix — it is re-attached
                      from the original).

The merge enforces:
  * every doc segment present exactly once
  * translated line count == original line count per segment (1:1 mapping)
  * translated content must not start with '%' unless the original did
  * \begin/\end environment names unchanged
  * TeX command-name multiset per doc segment unchanged (warnings)
  * reconstructed code segments byte-identical (sha256 == code.sha256)

Output: the translated .dtx written as UTF-8, LF. Exit code 0 only when the
hard checks all pass.
"""
import sys
import os
import json
import re
import glob
import hashlib

MARKER = re.compile(r'^###SEG (\d{4})###\s*$')
CMD_RE = re.compile(r'\\([A-Za-z@]+)')
ENV_RE = re.compile(r'\\(begin|end)\{([A-Za-z*]+)\}')


def parse_parts(workdir):
    """Read C*.txt part files; return {segment_number: [lines]}."""
    parts = sorted(glob.glob(os.path.join(workdir, 'C*.txt')))
    if not parts:
        print('ERROR: no C*.txt translation part files found in', workdir)
        sys.exit(2)
    segmap = {}
    cur = None
    buf = []

    def flush():
        if cur is not None:
            segmap[cur] = list(buf)

    for p in parts:
        with open(p, encoding='utf-8') as f:
            text = f.read()
        if text.endswith('\n'):
            text = text[:-1]
        for ln in text.split('\n'):
            if ln.endswith('\r'):
                ln = ln[:-1]
            m = MARKER.match(ln)
            if m:
                flush()
                cur = int(m.group(1))
                buf = []
            else:
                if cur is not None:
                    buf.append(ln)
    flush()
    return segmap


def cmd_multiset(text):
    return sorted(CMD_RE.findall(text))


def main():
    work, out = sys.argv[1], sys.argv[2]
    meta = json.load(open(os.path.join(work, 'segments.json'), encoding='utf-8'))
    src_path = meta['source_path']
    raw = open(src_path, 'rb').read()
    text = raw.decode('utf-8')
    lines = text.splitlines(keepends=True)

    # Re-derive segment structure with the same algorithm as l3split.
    import importlib.util
    spec = importlib.util.spec_from_file_location('l3split', os.path.join(os.path.dirname(__file__), 'l3split.py'))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    segs, _ = mod.split_lines(lines)

    doc_segs = [s for s in segs if s['kind'] == 'doc']
    for i, s in enumerate(doc_segs):
        s['n'] = i
        s['prefixes'] = []
        s['terminators'] = []
        s['contents'] = []
        for ln in s['lines']:
            content, term = mod._split_content(ln)
            pfx, rest = mod.extract_prefix(content)
            s['prefixes'].append(pfx)
            s['terminators'].append(term)
            s['contents'].append(rest)

    segmap = parse_parts(work)

    errors = []
    warnings = []

    # 1. presence
    for s in doc_segs:
        if s['n'] not in segmap:
            errors.append('segment %04d (%d lines) has no translation' % (s['n'], s['nlines']))
    extra = sorted(set(segmap) - set(s['n'] for s in doc_segs))
    for n in extra:
        errors.append('translation for unknown segment %04d' % n)
    if errors:
        for e in errors:
            print('ERROR:', e)
        sys.exit(1)

    # 2. per-segment checks
    for s in doc_segs:
        n = s['n']
        tlines = segmap[n]
        expect = len(s['prefixes'])
        if len(tlines) != expect:
            errors.append('segment %04d: line count %d != expected %d' % (n, len(tlines), expect))
            continue
        for i, (tl, ol) in enumerate(zip(tlines, s['contents'])):
            if tl.startswith('%') and not ol.startswith('%'):
                errors.append('segment %04d line %d: translated content starts with %% (did you re-add the %% prefix?)' % (n, i + 1))
        # environment names
        o_env = sorted(set(ENV_RE.findall('\n'.join(s['contents']))))
        t_env = sorted(set(ENV_RE.findall('\n'.join(tlines))))
        if o_env != t_env:
            errors.append('segment %04d: environment names differ\n  orig: %s\n  trans: %s'
                          % (n, o_env, t_env))
        # command multiset
        o_cmds = cmd_multiset('\n'.join(s['contents']))
        t_cmds = cmd_multiset('\n'.join(tlines))
        if o_cmds != t_cmds:
            from collections import Counter
            co, ct = Counter(o_cmds), Counter(t_cmds)
            diffs = []
            for k in sorted(set(co) | set(ct)):
                d = ct.get(k, 0) - co.get(k, 0)
                if d:
                    diffs.append('%s%+d' % (k, d))
            warnings.append('segment %04d: command-multiset diff: %s' % (n, ', '.join(diffs)))

    if errors:
        print('=== HARD ERRORS (%d) ===' % len(errors))
        for e in errors:
            print('ERROR:', e)
        print('Fix the translation part files and re-run l3merge.py.')
        sys.exit(1)

    # 3. reconstruct
    out_lines = []
    for s in segs:
        if s['kind'] == 'code':
            out_lines.extend(s['lines'])
        else:
            n = s['n']
            tlines = segmap[n]
            for i in range(len(s['prefixes'])):
                out_lines.append(s['prefixes'][i] + tlines[i] + s['terminators'][i])
    out_text = ''.join(out_lines)

    # 4. code identity
    code_orig = ''.join(''.join(s['lines']) for s in segs if s['kind'] == 'code')
    h_orig = hashlib.sha256(code_orig.encode('utf-8')).hexdigest()
    with open(os.path.join(work, 'code.sha256'), encoding='utf-8') as f:
        h_stored = f.read().strip()
    if h_orig != h_stored:
        errors.append('internal: code hash mismatch vs split time — rerun l3split.py')
        sys.exit(1)

    with open(out, 'w', encoding='utf-8', newline='') as f:
        f.write(out_text)
    with open(out, 'rb') as f:
        h_out_code = None
    # recompute code hash of the output for the report
    out_lines2 = out_text.splitlines(keepends=True)
    osegs, _ = mod.split_lines(out_lines2)
    code_out = ''.join(''.join(s['lines']) for s in osegs if s['kind'] == 'code')
    h_out = hashlib.sha256(code_out.encode('utf-8')).hexdigest()
    ok_code = (h_out == h_stored)

    print('MERGED OK: %s -> %s (%d bytes)' % (meta['source'], os.path.abspath(out), len(out_text.encode('utf-8'))))
    print('code sha256 match:', ok_code)
    print('doc segments merged:', len(doc_segs))
    if warnings:
        print('=== WARNINGS (%d) — review these segments ===' % len(warnings))
        for w in warnings:
            print('WARN:', w)
    else:
        print('no command-multiset warnings')
    if not ok_code:
        sys.exit(1)


if __name__ == '__main__':
    main()

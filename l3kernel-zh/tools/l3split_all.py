#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Split all 63 l3kernel target .dtx files into work directories under
<base>/work/<name>/ and write a manifest of segment stats."""
import os
import sys
import glob
import json
import importlib.util

BASE = r'C:\Users\jin\DoubaoWork\chats\2026-10-25\new-chat\l3kernel-zh'
SRC = r'F:\l3kernel'
WORK = os.path.join(BASE, 'work')

SKIP = {'l3doc.dtx', 'l3docstrip.dtx', 'expl3.dtx',
        'l3backend-basics.dtx', 'l3backend-box.dtx', 'l3backend-color.dtx',
        'l3backend-draw.dtx', 'l3backend-graphics.dtx', 'l3backend-header.dtx',
        'l3backend-opacity.dtx', 'l3backend-pdf.dtx', 'l3backend-pdfannot.dtx'}

spec = importlib.util.spec_from_file_location('l3split', os.path.join(BASE, 'tools', 'l3split.py'))
mod = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mod)

files = sorted(f for f in glob.glob(os.path.join(SRC, '*.dtx'))
               if os.path.basename(f) not in SKIP)
print('targets:', len(files))

manifest = []
failed = []
for f in files:
    name = os.path.basename(f)
    workdir = os.path.join(WORK, name)
    try:
        sys.argv = ['l3split.py', f, workdir]
        mod.main()
        with open(os.path.join(workdir, 'segments.json'), encoding='utf-8') as fj:
            meta = json.load(fj)
        doc_lines = sum(s['nlines'] for s in meta['segments'] if s['kind'] == 'doc')
        code_lines = sum(s['nlines'] for s in meta['segments'] if s['kind'] == 'code')
        n_doc = sum(1 for s in meta['segments'] if s['kind'] == 'doc')
        manifest.append({'name': name, 'n_doc': n_doc, 'doc_lines': doc_lines,
                         'code_lines': code_lines, 'total': doc_lines + code_lines})
    except Exception as e:
        failed.append((name, 'exception: %r' % e))

with open(os.path.join(BASE, 'work', 'manifest.json'), 'w', encoding='utf-8') as f:
    json.dump(manifest, f, ensure_ascii=False, indent=1)

print('\n=== manifest summary ===')
tot_doc = sum(m['doc_lines'] for m in manifest)
tot_code = sum(m['code_lines'] for m in manifest)
print('files: %d   doc lines: %d   code lines: %d' % (len(manifest), tot_doc, tot_code))
for m in sorted(manifest, key=lambda x: -x['doc_lines']):
    print('%-26s docsegs=%-4d doclines=%-5d codelines=%-6d total=%-6d' % (
        m['name'], m['n_doc'], m['doc_lines'], m['code_lines'], m['total']))
if failed:
    print('\nFAILED:')
    for n, e in failed:
        print(' ', n, e)

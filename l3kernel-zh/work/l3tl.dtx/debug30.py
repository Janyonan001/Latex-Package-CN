import re, json, pathlib, sys
sys.path.insert(0, r'C:\Users\jin\DoubaoWork\chats\2026-10-25\new-chat\l3kernel-zh\tools')
import importlib.util
spec = importlib.util.spec_from_file_location('l3split', r'C:\Users\jin\DoubaoWork\chats\2026-10-25\new-chat\l3kernel-zh\tools\l3split.py')
mod = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mod)

meta = json.load(open(r'C:\Users\jin\DoubaoWork\chats\2026-10-25\new-chat\l3kernel-zh\work\l3tl.dtx\segments.json', encoding='utf-8'))
raw = open(meta['source_path'], 'rb').read()
text = raw.decode('utf-8')
lines = text.splitlines(keepends=True)
segs, _ = mod.split_lines(lines)
doc_segs = [s for s in segs if s['kind'] == 'doc']
for i, s in enumerate(doc_segs):
    s['n'] = i
    s['contents'] = []
    for ln in s['lines']:
        content, term = mod._split_content(ln)
        pfx, rest = mod.extract_prefix(content)
        s['contents'].append(rest)

ENV_RE = re.compile(r'\\(begin|end)\{([A-Za-z*]+)\}')
for n in [30, 31, 32, 33]:
    s = doc_segs[n]
    print(f'=== SEG {n} ===')
    for i, c in enumerate(s['contents']):
        print(f'{i:3d}: {c!r}')
    print('envs:', sorted(set(ENV_RE.findall('\n'.join(s['contents'])))))

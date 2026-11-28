#!/usr/bin/env python3
# -*- coding: utf-8 -*-
import io, re

base = r'C:\Users\jin\DoubaoWork\chats\2026-10-25\new-chat\l3kernel-zh\l3regex.dtx'
lines = io.open(base, encoding='utf-8').read().splitlines()

# classify each line's _\  context crudely: inside \verb*&..&, |..|, verbatim env, \cs{}, \texttt{}, plain
ctx_counter = {}
for i, l in enumerate(lines):
    body = l[1:] if l.startswith('%') else l
    if '\\_' not in body:
        continue
    # find \verb spans and verbatim env and |...| spans to mark protected zones
    protected = [False] * len(body)
    # \verb*?<delim> ... <delim> on same line
    for m in re.finditer(r'\\verb\*?([^a-zA-Z{}])', body):
        d = m.group(1)
        end = body.find(d, m.end())
        if end != -1:
            for k in range(m.start(), end + 1):
                protected[k] = True
    # \begin{verbatim} ... \end{verbatim} (multi-line not tracked here, flag line-level)
    ctx = 'mixed'
    for m in re.finditer(r'\\_', body):
        j = m.start()
        if protected[j]:
            ctx = 'verbatim-protected'
            break
    else:
        # which brace group is it in? scan backwards for nearest \cs{ or \texttt{ etc.
        before = body[:j]
        m2 = re.search(r'\\(?:cs|texttt|text|tn|meta|Arg)\{([^{}]*)$', before)
        if m2:
            ctx = 'inside-' + m2.group(1)
        else:
            ctx = 'plain'
    ctx_counter[ctx] = ctx_counter.get(ctx, 0) + 1
    if ctx == 'plain' or ctx == 'verbatim-protected':
        print('%d [%s]: %s' % (i + 1, ctx, body[:110]))
print('--- context tally ---')
for k, v in sorted(ctx_counter.items()):
    print('%s: %d' % (k, v))

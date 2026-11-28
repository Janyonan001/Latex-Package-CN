import pathlib, re
p = pathlib.Path('C001.txt')
text = p.read_text(encoding='utf-8')

blocks = {}
order = []
cur = None
for line in text.split('\n'):
    m = re.match(r'^###SEG (\d+)###$', line)
    if m:
        cur = int(m.group(1))
        blocks[cur] = []
        order.append(cur)
    elif cur is not None:
        blocks[cur].append(line)

b5 = blocks[5]
new_b5 = b5[:559] + [
    r'\begin{variable}{\g_peek_token}',
    '由 \\cs{peek_gafter:Nw} 设置的记号，',
    '可按上文所述用于测试。',
    r'\end{variable}',
] + b5[563:]
blocks[5] = new_b5
print('seg 5 new len:', len(new_b5))

out = []
for n in order:
    out.append(f'###SEG {n:04d}###')
    out.extend(blocks[n])
p.write_text('\n'.join(out), encoding='utf-8', newline='')

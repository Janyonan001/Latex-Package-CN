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

# Fix seg 52 lines 50-53
b52 = blocks[52]
new_b52 = b52[:50] + [
    '若此第一个字符是 |:|，',
    '则我们有一个原语',
    '或 \\cs{tex_undefined:D}；若它是 |"| 或数字，',
    '则记号不是原语。',
] + b52[54:]
blocks[52] = new_b52
print('seg 52 new len:', len(new_b52))

out = []
for n in order:
    out.append(f'###SEG {n:04d}###')
    out.extend(blocks[n])
p.write_text('\n'.join(out), encoding='utf-8', newline='')

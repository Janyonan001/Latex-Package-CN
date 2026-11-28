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

b = blocks[48]
b[18] = '与另一个字符串比较。注意 ``font\'\' 辅助函数由空格后接'
b[19] = '``\\texttt{font}\'\' 分隔。这避免了下方对 \\tn{font} 原语的'
blocks[48] = b

out = []
for n in order:
    out.append(f'###SEG {n:04d}###')
    out.extend(blocks[n])
p.write_text('\n'.join(out), encoding='utf-8', newline='')
print('done')
print(repr(b[18]))
print(repr(b[19]))

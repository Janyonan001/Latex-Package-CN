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

new_b38 = [
    r'\end{macro}',
    r'\end{macro}',
    r'\end{macro}',
    r'\end{macro}',
    '',
    r'\begin{macro}[EXP]',
    '{',
    r'\prop_item:Nn, \prop_item:NV, \prop_item:No, \prop_item:Ne,',
    r'\prop_item:cn, \prop_item:cV, \prop_item:co, \prop_item:ce',
    '}',
    r'\begin{macro}[EXP]{\@@_item:nnn}',
    '以可展开方式获取扁平属性列表中与键对应的值，只需用 \\cs{prop_map_tokens:Nn}',
    '遍历属性列表。',
    '辅助函数 \\cs{@@_item:nnn} 接收搜索串~|#1|、',
    '键~|#2| 和值~|#3|，',
    '并酌情返回。',
]
blocks[38] = new_b38
print('seg 38 new len:', len(new_b38))

out = []
for n in order:
    out.append(f'###SEG {n:04d}###')
    out.extend(blocks[n])
p.write_text('\n'.join(out), encoding='utf-8', newline='')

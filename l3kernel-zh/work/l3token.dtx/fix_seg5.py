import pathlib, re
p = pathlib.Path('C001.txt')
text = p.read_text(encoding='utf-8')

# Parse blocks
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

# Fix seg 5: lines 81-89
b5 = blocks[5]
new_block = b5[:81] + [
    r'\begin{variable}[added = 2012-01-23, updated = 2015-11-11]{\l_char_special_seq}',
    '用于跟踪在文档层面处理类逐字材料时需要',
    '特殊处理的记号，因为它们不属于 \\meta{字母}',
    '（字符类别码~$11$）或 \\meta{其他}（字符类别码~$12$）类别。',
    '序列中的每项由单个转义记号组成，',
    '例如反斜杠用 |\\\\|、左花括号用 |\\{|。^^A }',
    '转义记号在为一般文档使用而定义时',
    '应被加入序列。',
    r'\end{variable}',
] + b5[90:]
blocks[5] = new_block
print('seg 5 new len:', len(new_block))

# Rebuild
out = []
for n in order:
    out.append(f'###SEG {n:04d}###')
    out.extend(blocks[n])
p.write_text('\n'.join(out), encoding='utf-8', newline='')

import io, sys

def patch(path, pairs):
    t = open(path, encoding='utf-8').read()
    for old, new in pairs:
        assert t.count(old) == 1, 'not unique/found: %r (count=%d)' % (old[:50], t.count(old))
        t = t.replace(old, new)
    open(path, 'w', encoding='utf-8', newline='').write(t)
    print('patched', path)

base = r'C:\Users\jin\DoubaoWork\chats\2026-10-25\new-chat\l3kernel-zh\work\l3tl-analysis.dtx'

patch(base + r'\C001.txt', [
    # seg 0002: add line in delimited-args paragraph
    ('使用定界参数使我们在 \\pkg{l3str-convert} 中做编码转换时能够\n逐步构建 \\meta{记号}。另一方面，定界符 \\cs{s_@@} 不得在',
     '使用定界参数使我们能够构建 \\meta{记号}，\n逐步地——在 \\pkg{l3str-convert} 中做编码转换时。\n另一方面，定界符 \\cs{s_@@} 不得在'),
    # seg 0002: add line in rule paragraph
    ('当前把 \\meta{记号} 转换为一组平衡的 \\meta{记号} 的规则是：\n这组 \\meta{记号} 既',
     '当前把 \\meta{记号} 转换为一组平衡的\n\\meta{记号} 的规则是：\n这组 \\meta{记号} 既'),
    # seg 0004: merge two lines
    ('后续记号转换为字符串再探测它：那时所用的\n记号变量是\n',
     '后续记号转换为字符串再探测它：那时所用的记号变量是\n'),
    # seg 0012: prepend missing two lines
    ('###SEG 0012###\n\\begin{macro}[EXP]{\\@@_analysis_extract_charcode:}',
     '###SEG 0012###\n\\end{variable}\n\n\\begin{macro}[EXP]{\\@@_analysis_extract_charcode:}'),
])

patch(base + r'\C002.txt', [
    # seg 0041: merge three lines into two
    ('以 \\cs{group_end:} 开始，由于 |#1|\n起初是可展开的，它未被重定义，\n并恢复 |#1| 的定义。',
     '以 \\cs{group_end:} 开始，由于 |#1| 起初是可展开的，\n它未被重定义，并恢复 |#1| 的定义。'),
])

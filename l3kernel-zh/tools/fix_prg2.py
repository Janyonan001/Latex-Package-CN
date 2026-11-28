def patch(path, pairs):
    t = open(path, encoding='utf-8').read()
    for old, new in pairs:
        c = t.count(old)
        assert c == 1, 'count=%d for %r' % (c, old[:40])
        t = t.replace(old, new)
    open(path, 'w', encoding='utf-8', newline='').write(t)
    print('patched', path)

base = r'C:\Users\jin\DoubaoWork\chats\2026-10-25\new-chat\l3kernel-zh\work\l3prg.dtx'

patch(base + r'\C001.txt', [
    # seg 0002 bool_to_str: 2 -> 3
    (r'根据 \meta{布尔值} 或 \meta{布尔' + '\n' + r'表达式} 的逻辑真值展开为字符串 \texttt{true} 或 \texttt{false}。',
     r'根据 \meta{布尔值} 或 \meta{布尔' + '\n' + r'表达式} 的逻辑真值' + '\n' + r'展开为字符串 \texttt{true} 或 \texttt{false}。'),
    # seg 0004: 4 -> 5
    (r'可以使用如下条件函数获得最小（惰性）求值，即' + '\n' + r'\cs{bool_lazy_all:nTF}、\cs{bool_lazy_and:nnTF}、\cs{bool_lazy_any:nTF}' + '\n' + r'或 \cs{bool_lazy_or:nnTF}，它们只在需要确定' + '\n' + r'结果真值时才对其布尔表达式参数求值。例如，对布尔表达式',
     r'可以使用如下条件函数获得最小（惰性）求值，即' + '\n' + r'\cs{bool_lazy_all:nTF}、\cs{bool_lazy_and:nnTF}、\cs{bool_lazy_any:nTF}' + '\n' + r'或 \cs{bool_lazy_or:nnTF}。这些函数只在需要确定' + '\n' + r'结果真值时，才对其布尔表达式参数求值。例如，对' + '\n' + r'布尔表达式'),
    # seg 0006 group_align: +1
    (r'使用 \cs{peek_after:Nw} 之类的函数就会导致对内部' + '\n' + r'\tn{endtemplate} 记号的非法比较，从而产生',
     r'使用 \cs{peek_after:Nw} 之类的函数' + '\n' + r'就会导致对内部 \tn{endtemplate} 记号的非法比较，从而产生'),
    # seg 0013: content 5 -> 6
    (r'此函数对一个布尔表达式求值，并把第一个' + '\n' + r'参数赋值为 \cs{c_true_bool} 或 \cs{c_false_bool}。同样，' + '\n' + r'我们加入了一些检查代码。重要的是在应用' + '\n' + r'\tn{chardef} 原语之前先对表达式求值，因为该' + '\n' + r'原语在查看右侧之前就把左侧设置为 \cs{scan_stop:}。',
     r'此函数对一个布尔表达式求值，并把第一个' + '\n' + r'参数赋值为 \cs{c_true_bool} 或 \cs{c_false_bool}。同样，' + '\n' + r'我们加入了一些检查代码。重要的是在应用' + '\n' + r'\tn{chardef} 原语之前先对表达式求值，' + '\n' + r'因为该原语在查看右侧之前就把左侧设置为' + '\n' + r'\cs{scan_stop:}。'),
])

patch(base + r'\C002.txt', [
    # seg 0024 paragraph1: 6 -> 7
    (r'对一个谓词列表的真值求值，使用的输入语法' + '\n' + r'与其他编程语言略有相似：用 |(| 和 |)|' + '\n' + r'分组，用 |!| 表示逻辑\enquote{非}，用 |&&| 表示逻辑\enquote{与}，',
     r'对一个谓词列表的真值求值，使用的输入语法' + '\n' + r'与其他编程语言中的输入语法' + '\n' + r'略有相似：用 |(| 和 |)|' + '\n' + r'分组，用 |!| 表示逻辑\enquote{非}，用 |&&| 表示逻辑\enquote{与}，'),
    # seg 0028: 4 -> 5
    (r'Open 运算在丢弃左括号后开始一个子表达式。' + '\n' + r'这是通过调用 GetNext（它最终会' + '\n' + r'丢弃对应的右括号）完成的，并附带一个' + '\n' + r'后处理步骤，在组之后寻找 And、Or 或 Close。',
     r'Open 运算在丢弃左括号后开始一个子表达式。' + '\n' + r'这是通过调用 GetNext（它最终会' + '\n' + r'丢弃对应的右括号）完成的，并附带一个' + '\n' + r'后处理步骤：它在该组之后寻找 And、Or' + '\n' + r'或 Close。'),
])

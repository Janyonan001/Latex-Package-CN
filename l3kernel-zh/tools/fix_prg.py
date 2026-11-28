import sys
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
    # seg 0001 item4: split
    (r'\item \cs[no-index]{\meta{名称}:\meta{参数说明符}TF} --- 比原 \meta{参数说明符}' + '\n' + r'要求多两个参数的函数。第一个额外参数中的 \meta{真分支}',
     r'\item \cs[no-index]{\meta{名称}:\meta{参数说明符}TF} --- 比原 \meta{参数说明符}' + '\n' + r'要求多两个参数的函数。第一个额外参数中的' + '\n' + r'\meta{真分支}'),
    # seg 0002 return-fn paragraph: +1
    (r'不可展开的内容，包括这两个函数自身的其他调用。',
     r'不可展开的内容，包括这两个函数自身的' + '\n' + r'其他调用。'),
    # seg 0002 bool-section paragraph: +2
    (r'本节描述一种与条件处理密切相关的布尔数据类型：' + '\n' + r'有时你希望根据某个开关（例如 draft/final）的值' + '\n' + r'执行某些代码，有时又可能希望把它当作',
     r'本节描述一种布尔数据类型，它与条件处理' + '\n' + r'密切相关：有时你希望根据某个开关' + '\n' + r'（例如 draft/final）的值执行某些代码，' + '\n' + r'有时又可能希望把它当作'),
    (r'\cs{c_false_bool}。除了避免上述问题外，这还使我们' + '\n' + r'能够实现一个简单的布尔解析器，支持 And、Or、Not' + '\n' + r'等逻辑运算，既适用于布尔类型，也适用于谓词函数。',
     r'\cs{c_false_bool}。除了避免上述问题外，它还使我们' + '\n' + r'能够实现一个简单的布尔解析器，支持' + '\n' + r'逻辑运算 And、Or、Not 等，这些运算随后可用于' + '\n' + r'布尔类型与谓词函数。'),
    # seg 0002 bool_to_str: +1
    (r'根据 \meta{布尔值} 或 \meta{布尔表达式} 的' + '\n' + r'逻辑真值展开为字符串 \texttt{true} 或 \texttt{false}。',
     r'根据 \meta{布尔值} 或 \meta{布尔' + '\n' + r'表达式} 的逻辑真值展开为字符串 \texttt{true} 或 \texttt{false}。'),
    # seg 0004: +1
    (r'可以使用如下条件函数获得最小（惰性）求值：' + '\n' + r'\cs{bool_lazy_all:nTF}、\cs{bool_lazy_and:nnTF}、\cs{bool_lazy_any:nTF}' + '\n' + r'或 \cs{bool_lazy_or:nnTF}，它们只在需要确定结果真值时' + '\n' + r'才对其布尔表达式参数求值。例如，对布尔表达式',
     r'可以使用如下条件函数获得最小（惰性）求值，即' + '\n' + r'\cs{bool_lazy_all:nTF}、\cs{bool_lazy_and:nnTF}、\cs{bool_lazy_any:nTF}' + '\n' + r'或 \cs{bool_lazy_or:nnTF}，它们只在需要确定' + '\n' + r'结果真值时才对其布尔表达式参数求值。例如，对布尔表达式'),
    # seg 0005 bool_not_p:nn: +1
    (r'布尔表达式内 |!(|\meta{布尔表达式}|)| 的函数形式。',
     r'它是布尔表达式中 |!(|\meta{布尔表达式}|)|' + '\n' + r'的函数形式。'),
    # seg 0006 group_align_safe: +1
    (r'这些函数用于把 \TeX{} 对齐环境中的内容' + '\n' + r'包裹在一个特殊构造的组内。该组的设计',
     r'这些函数用于把 \TeX{} 对齐环境中的' + '\n' + r'内容包裹在一个特殊构造的组内。该组的设计'),
    # seg 0013: +1
    (r'此函数对一个布尔表达式求值，并把第一个' + '\n' + r'参数赋值为 \cs{c_true_bool} 或 \cs{c_false_bool}。同样，' + '\n' + r'我们加入了一些检查代码。重要的是先对' + '\n' + r'表达式求值，再应用 \tn{chardef} 原语，因为该',
     r'此函数对一个布尔表达式求值，并把第一个' + '\n' + r'参数赋值为 \cs{c_true_bool} 或 \cs{c_false_bool}。同样，' + '\n' + r'我们加入了一些检查代码。重要的是在应用' + '\n' + r'\tn{chardef} 原语之前先对表达式求值，因为该'),
])

patch(base + r'\C002.txt', [
    # seg 0028: +1
    (r'Open 运算在丢弃左括号后开始一个子表达式。' + '\n' + r'做法是调用 GetNext（它最终会' + '\n' + r'丢弃对应的右括号），并附带一个',
     r'Open 运算在丢弃左括号后开始一个子表达式。' + '\n' + r'这是通过调用 GetNext（它最终会' + '\n' + r'丢弃对应的右括号）完成的，并附带一个'),
])

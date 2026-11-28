# -*- coding: utf-8 -*-
import io, os

base = r"C:\Users\jin\DoubaoWork\chats\2026-10-25\new-chat\l3kernel-zh\work\l3msg.dtx"

def patch(fname, old, new, count=1):
    p = os.path.join(base, fname)
    with io.open(p, encoding="utf-8", newline="") as f:
        t = f.read()
    c = t.count(old)
    assert c == count, "%s: expected %d, got %d" % (fname, count, c)
    t = t.replace(old, new)
    with io.open(p, "w", encoding="utf-8", newline="") as f:
        f.write(t)
    print("OK", fname, count)

# C001: msg_show_item para (+1)
patch("C001.txt",
"一组条目或键--值对。\\cs{msg_show_item:n} 的输出\n产生一个换行、前缀 |>|、两个空格，\n然后是其参数的加花括号字符串表示。\n带两个参数的版本用 \\verb*|  =>  | 分隔键与值，\n\\texttt{unbraced} 版本则不打印外层花括号。",
"一组条目或键--值对。\\cs{msg_show_item:n} 的输出\n产生一个换行、前缀 |>|、两个空格，\n然后是其参数的加花括号字符串表示。\n带两个参数的版本用 \\verb*|  =>  | 分隔键与值，\n\\texttt{unbraced} 版本则不打印外层\n花括号。")

# C001: seq_map para (+1)
patch("C001.txt",
"这些函数适合与 \\cs{seq_map_function:NN}、\\cs{prop_map_function:NN}\n等迭代函数配合使用。例如，对于包含 |a|、\n|{b}| 与 |\\c| 的序列 \\cs[no-index]{l_tmpa_seq}，",
"这些函数适合与 \\cs{seq_map_function:NN}、\\cs{prop_map_function:NN}\n等迭代函数配合使用。例如，对于序列\n\\cs[no-index]{l_tmpa_seq}，若它包含 |a|、\n|{b}| 与 |\\c|，")

# C002: intro paragraph (+2)
patch("C002.txt",
"在极少数情况下，可能需要在仅能展开的上下文中\n产生错误。本节中的函数只应在无法使用上一节的\n\\cs{msg_error:nnnnnn} 或其他不可展开命令作为替代\n方案时才使用。尽管接口与不可展开消息\n相似，可展开错误在内部必须以与普通错误\n消息非常不同的方式处理，因为向终端或日志\n打印内容的工具都不是可展开的。因此，|\\{|、|\\\\|\n之类的简写不起作用，消息必须非常短（在默认设置下，\n大约 50 个字符后即被截断）。\n建议把最重要的信息放在最前面，以确保消息即使\n被截断也可理解。可展开消息的另一个特点是：\n它们不能被用户重定向或关闭。",
"在极少数情况下，可能需要在仅能展开的上下文中\n产生错误。本节中的函数只应在无法使用上一节的\n\\cs{msg_error:nnnnnn} 或其他不可展开命令作为替代\n方案时才使用。尽管接口与不可展开消息的\n相似，可展开错误在内部必须以与普通错误\n消息非常不同的方式处理，因为向终端或日志\n打印内容的工具都不是可展开的。因此，|\\{|、|\\\\|\n之类的简写不起作用，消息必须非常短（在默认设置下，\n大约 50 个字符后即被截断）。建议把最重要的\n信息放在最前面，以确保消息即使被截断\n也可理解。可展开消息的另一个特点是：它们不能\n被用户重定向或关闭。")

# C003: seg0009 (+1)
patch("C003.txt",
"允许多重重定向。给目标类别提供空参数即可\n取消重定向。重定向到一个不存在的类别会立即\n抛出错误。通过消除从造成循环的那条重定向的\n目标出发的重定向，可以防止无限循环。即，若\n按此顺序请求了 $A \\to B$、$B \\to C$ 与 $C \\to A$\n三条重定向，则 $A \\to B$ 重定向被取消。",
"允许多重重定向。给目标类别提供空参数即可\n取消重定向。重定向到一个不存在的类别会立即\n抛出错误。通过消除从造成循环的那条重定向的\n目标出发的重定向，可以防止无限循环。\n即，若按此顺序请求了 $A \\to B$、$B \\to C$\n与 $C \\to A$ 三条重定向，\n则 $A \\to B$ 重定向被取消。")

# C003: seg0025 first para (+1)
patch("C003.txt",
"它用空格填满输出。两个末尾闭合花括号也被\n变成空格以隐藏起来。",
"它用空格填满输出。两个末尾闭合花括号\n也被变成空格以隐藏起来。")

# C003: seg0025 second para (+1)
patch("C003.txt",
"需要在 \\tn{errmessage} 之后插入记号，这些记号会\n挡住用户可能插入的记号。这是不可避免的。",
"需要在 \\tn{errmessage} 之后插入记号，这些记号会\n挡住用户可能插入的记号。\n这是不可避免的。")

# C003: seg0048 (+1)
patch("C003.txt",
"循环即被中断。找到重定向后，中断映射；\n若该重定向的目标是同一类别，就用该类别输出代码，\n否则把目标设为新的当前类别，并继续查找\n进一步的重定向。那些重定向至少应与 |##1| 同样具体。",
"循环即被中断。找到重定向后，中断映射；\n若该重定向的目标是同一类别，\n就用该类别输出代码，否则把目标设为新的当前类别，\n并继续查找进一步的重定向。那些重定向\n至少应与 |##1| 同样具体。")

print("ALL PATCHED")

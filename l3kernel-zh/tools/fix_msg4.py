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

# C001: msg_show paragraph 8 -> 9 lines
patch("C001.txt",
"发出 \\meta{宏包名} 信息 \\meta{消息}，把\n\\meta{参数一} 至 \\meta{参数四} 传给生成文本的函数。该\n信息文本显示在终端上，且本次 \\TeX{} 运行以类似于\n\\cs{tl_show:n} 的方式被中断。它与 \\cs{msg_show_item:n}\n及类似函数配合使用，以完整打印\n复杂变量的内容。若格式化后的文本\n在行首不含 |>~|，则在末尾附加一行 |>~.|。\n此外，若末尾没有句号，还会补上一个句号。",
"发出 \\meta{宏包名} 信息 \\meta{消息}，把\n\\meta{参数一} 至 \\meta{参数四} 传给生成文本的函数。\n该信息文本显示在终端上，且本次 \\TeX{} 运行\n以类似于 \\cs{tl_show:n} 的方式被中断。\n它与 \\cs{msg_show_item:n} 及类似函数配合使用，\n以完整打印复杂变量的内容。\n若格式化后的文本在行首不含 |>~|，\n则在末尾附加一行 |>~.|。\n此外，若末尾没有句号，还会补上一个句号。")

# C002: intro paragraph 12 -> 14 lines
patch("C002.txt",
"在极少数情况下，可能需要在仅能展开的上下文中\n产生错误。本节中的函数只应在无法使用上一节的\n\\cs{msg_error:nnnnnn} 或其他不可展开命令作为替代\n方案时才使用。尽管接口与不可展开消息的\n相似，可展开错误在内部必须以与普通错误\n消息非常不同的方式处理，因为向终端或日志\n打印内容的工具都不是可展开的。因此，|\\{|、|\\\\|\n之类的简写不起作用，消息必须非常短（在默认设置下，\n大约 50 个字符后即被截断）。建议把最重要的\n信息放在最前面，以确保消息即使被截断\n也可理解。可展开消息的另一个特点是：它们不能\n被用户重定向或关闭。",
"在极少数情况下，可能需要在仅能展开的\n上下文中产生错误。本节中的函数只应在\n无法使用上一节的 \\cs{msg_error:nnnnnn} 或其他\n不可展开命令作为替代方案时才使用。尽管\n接口与不可展开消息相似，可展开错误在内部\n必须以与普通错误非常不同的方式处理，\n因为向终端或日志打印内容的工具都不是\n可展开的。因此，|\\{|、|\\\\| 之类的简写不起作用，\n消息必须非常短（在默认设置下，大约\n50 个字符后即被截断）。建议把最重要的\n信息放在最前面，以确保消息即使被截断\n也可理解。可展开消息的另一个特点是：\n它们\n不能被用户重定向或关闭。")

# C003: seg0025 first paragraph 12 -> 13 lines
patch("C003.txt",
"这个过程的关键部分从让消息与日志主体之间\n产生一些视觉分隔开始。错误消息需要在把所有东西\n都做成\\enquote{不可见}的情况下打印出来：\\TeX{} 自身的\n信息涉及调用 \\tn{errmessage} 的那个宏，以及\n\\tn{errmessage} 参数的末尾（包括闭合花括号）。\n我们用一个活动字符 |!| 来调用 \\tn{errmessage} 原语，\n并用 \\cs{use_none:n} \\Arg{空格} 结束它的参数，\n它用空格填满输出。两个末尾闭合花括号\n也被变成空格以隐藏起来。我们修改活动 |!| 定义所在的\n组在发出消息之前就结束：这保证了在命令行\n输入 |I| 插入的记号是在消息完全清理完毕之后\n才插入的。",
"这个过程的关键部分从让消息与日志\n主体之间产生一些视觉分隔开始。错误消息需要\n在把所有东西都做成\\enquote{不可见}的情况下打印出来：\n\\TeX{} 自身的信息涉及调用 \\tn{errmessage} 的那个宏，\n以及 \\tn{errmessage} 参数的末尾（包括闭合花括号）。\n我们用一个活动字符 |!| 来调用 \\tn{errmessage} 原语，\n并用 \\cs{use_none:n} \\Arg{空格} 结束它的参数，\n它用空格填满输出。两个末尾闭合花括号\n也被变成空格以隐藏起来。我们修改活动 |!| 定义\n所在的组在发出消息之前就结束：这保证了在命令行\n输入 |I| 插入的记号是在消息完全清理完毕之后\n才插入的。")

print("ALL PATCHED")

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

# C002: seg0009 (+1)
patch("C002.txt",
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

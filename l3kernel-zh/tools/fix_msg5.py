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

# C002: seg0004 ending split (+1)
patch("C002.txt",
"每条消息都有一个\\enquote{名称}，可用于在发出该消息时改变其行为。因此我们可以",
"每条消息都有一个\\enquote{名称}，\n可用于在发出该消息时改变其行为。因此我们可以")

# C003: seg0025 first paragraph 12 -> 13 lines
patch("C003.txt",
"以及 \\tn{errmessage} 参数的末尾（包括闭合花括号）。\n我们用一个活动字符 |!| 来调用 \\tn{errmessage} 原语，\n并用 \\cs{use_none:n} \\Arg{空格} 结束它的参数，",
"以及 \\tn{errmessage} 参数的末尾，\n包括闭合花括号。我们用一个活动字符 |!|\n来调用 \\tn{errmessage} 原语，\n并用 \\cs{use_none:n} \\Arg{空格} 结束它的参数，")

print("ALL PATCHED")

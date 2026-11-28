import re

lines = [
r"\end{macro}",
r"\end{macro}",
"",
r"\begin{macro}{\seq_pop_right:NN, \seq_pop_right:cN}",
r"\UnitTested",
r"\begin{macro}{\seq_gpop_right:NN, \seq_gpop_right:cN}",
r"\UnitTested",
r"\begin{macro}{\@@_pop_right:NNN, \@@_pop_right_loop:nn}",
r"从右端弹出的方法稍复杂一些，但确实",
r"使用了与从右端取值相同的一些思路。需要的是一种",
r"\enquote{灵活长度}的方式来设置记号列表变量。这",
r"由 |{ \if_false: } \fi:| \ldots{}",
r"|\if_false: { \fi: }| 结构提供。使用 \texttt{x}-型",
r"展开和 \cs{@@_item:n} 的\enquote{不展开}定义，",
r"将 $n$ 个条目的序列中最左端的 $n-1$ 个条目存",
r"回序列。这需要一个长度未知的循环，因此使用",
r"奇怪的 \cs{if_false:} 方式包含花括号。当到达序列的最后一个条目",
r"时，插入赋值的右花括号，并在最后一个",
r"条目前面插入 |\tl_set:Nn #3|。因此这完成了弹出赋值。",
r"再执行一次迭代，参数为空并使用 \cs{use_none:nn}，",
r"它",
r"最终停止循环。",
]

assert len(lines) == 22, "expected 22, got %d" % len(lines)

p = "C001.txt"
with open(p, "r", encoding="utf-8") as f:
    txt = f.read()
newblock = "###SEG 0046###\n" + "\n".join(lines) + "\n"
txt2 = re.sub(r"###SEG 0046###.*?(?=###SEG 0047###)", lambda m: newblock, txt, flags=re.S)
with open(p, "w", encoding="utf-8", newline="\n") as f:
    f.write(txt2)
print("done, lines:", len(lines))

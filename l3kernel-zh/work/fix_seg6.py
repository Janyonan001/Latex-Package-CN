import io

f = r"C:\Users\jin\DoubaoWork\chats\2026-10-25\new-chat\l3kernel-zh\work\l3fp.dtx\C001.txt"
with io.open(f, "r", encoding="utf-8") as fh:
    c = fh.read()

# SEG 0006 splits - match original line breaks
splits = [
    # +,- function: original 6 lines, we had 5
    ("计算两个 \\meta{操作数} 的和或差。\n$\\infty-\\infty$ 时发生\\enquote{无效操作}异常。",
     "计算两个 \\meta{操作数} 的和或差。\n\\enquote{无效操作}异常在\n$\\infty-\\infty$ 时发生。"),
    # *,/ function: split long lines
    ("$\\infty/\\infty$、$0/0$ 或 $0*\\infty$ 时发生\\enquote{无效操作}异常。",
     "$\\infty/\\infty$、$0/0$ 或 $0*\\infty$ 时\n发生\\enquote{无效操作}异常。"),
    ("\\meta{操作数_2} 是元组的情况。其他组合产生\\enquote{无效操作}\n异常和 \\nan{} 结果。",
     "\\meta{操作数_2} 是元组的情况。\n其他组合产生\\enquote{无效操作}\n异常和 \\nan{} 结果。"),
    # unary function
    ("一元 |+| 不做任何事，一元 |-| 改变\n\\meta{操作数} 的符号（元组则改变所有分量），\n|!| \\meta{操作数} 在 \\meta{操作数} 为假\n（$\\pm 0$）时求值为 $1$，否则为 $0$（这是 \\texttt{not}\n布尔函数）。这些运算从不引发异常。",
     "一元 |+| 不做任何事，\n一元 |-| 改变 \\meta{操作数} 的符号\n（元组则改变所有分量），\n|!| \\meta{操作数} 在 \\meta{操作数} 为假\n（$\\pm 0$）时求值为 $1$，否则为 $0$\n（这是 \\texttt{not} 布尔函数）。\n这些运算从不引发异常。"),
    # **,^ function
    ("将 \\meta{操作数_1} 求为 \\meta{操作数_2} 次幂。\n此运算右结合，因此 \\texttt{2 ** 2 ** 3} 等于",
     "将 \\meta{操作数_1} 求为 \\meta{操作数_2} 次幂。\n此运算右结合，\n因此 \\texttt{2 ** 2 ** 3} 等于"),
    ("$2^{2^{3}} = 256$。若 \\meta{操作数_1} 为负或 $-0$，则：\n结果符号为 $+$ 若 \\meta{操作数_2} 为无穷，\n或为 $(-1)^p$ 若 \\meta{操作数_2} 为 $p/5^q$（$p$、$q$ 为整数）；",
     "$2^{2^{3}} = 256$。\n若 \\meta{操作数_1} 为负或 $-0$，则：\n结果符号为 $+$ 若 \\meta{操作数_2} 为无穷，\n或为 $(-1)^p$ 若 \\meta{操作数_2} 为 $p/5^q$（$p$、$q$ 为整数）；"),
    ("结果为 $+0$ 若\n|abs(|\\meta{操作数_1}|)^|\\meta{操作数_2}| 求值为零；其他\n情况发生\\enquote{无效操作}异常，因为\n符号无法确定。将 $\\pm 0$ 求为有限严格负数幂时发生\n\\enquote{除以零}。",
     "结果为 $+0$ 若\n|abs(|\\meta{操作数_1}|)^|\\meta{操作数_2}| 求值为零；\n其他情况发生\\enquote{无效操作}异常，\n因为符号无法确定。\n将 $\\pm 0$ 求为有限严格负数幂时发生\n\\enquote{除以零}。"),
    # abs
    ("计算 \\meta{浮点表达式} 的绝对值。若操作数是\n元组，发生\\enquote{无效操作}。此运算在其他情况下\n不引发异常。另见 \\cs{fp_abs:n}。",
     "计算 \\meta{浮点表达式} 的绝对值。\n若操作数是元组，发生\\enquote{无效操作}。\n此运算在其他情况下不引发异常。\n另见 \\cs{fp_abs:n}。"),
    # exp
    ("计算 \\meta{浮点表达式} 的指数。\n\\enquote{下溢}和\\enquote{溢出}在适当时候发生。\n若操作数是元组，发生\\enquote{无效操作}。",
     "计算 \\meta{浮点表达式} 的指数。\n\\enquote{下溢}和\\enquote{溢出}在适当时候发生。\n若操作数是元组，发生\\enquote{无效操作}。"),
    # fact
    ("计算 \\meta{浮点表达式} 的阶乘。若 \\meta{浮点表达式}\n是 $-0$ 到 $3248$（含）之间的整数，结果有限\n且正确舍入。更大的正整数给出 $+\\infty$ 并\n\\enquote{溢出}，而 $|fact(|{+\\infty}|)|=+\\infty$ 且\n$|fact(nan)|=|nan|$ 无异常。所有其他输入给出 \\nan{}\n并\\enquote{无效操作}异常。",
     "计算 \\meta{浮点表达式} 的阶乘。\n若 \\meta{浮点表达式} 是 $-0$ 到 $3248$（含）之间的整数，\n结果有限且正确舍入。\n更大的正整数给出 $+\\infty$ 并\\enquote{溢出}，\n而 $|fact(|{+\\infty}|)|=+\\infty$ 且\n$|fact(nan)|=|nan|$ 无异常。\n所有其他输入给出 \\nan{} 并\\enquote{无效操作}异常。"),
    # ln
    ("计算 \\meta{浮点表达式} 的自然对数。负数\n没有（实）对数，因此这种情况下引发\\enquote{无效\n操作}，包括 $\\ln(-0)$。\n求值 $\\ln(+0) = -\\infty$ 时发生\\enquote{除以零}。",
     "计算 \\meta{浮点表达式} 的自然对数。\n负数没有（实）对数，\n因此这种情况下引发\\enquote{无效操作}，\n包括 $\\ln(-0)$。\n求值 $\\ln(+0) = -\\infty$ 时发生\\enquote{除以零}。"),
    # logb
    ("确定 \\meta{浮点表达式} 的指数，即其绝对值的\n底 $10$ 对数的 floor。求值 $\\operatorname{logb}(\\pm 0) = -\\infty$ 时发生\n\\enquote{除以零}。",
     "确定 \\meta{浮点表达式} 的指数，\n即其绝对值的底 $10$ 对数的 floor。\n求值 $\\operatorname{logb}(\\pm 0) = -\\infty$ 时发生\n\\enquote{除以零}。"),
    ("其他特殊值为 $\\operatorname{logb}(\\pm\\infty)=+\\infty$\n和 $\\operatorname{logb}(\\nan{})=\\nan{}$。若操作数是元组\n或 \\nan{}，则发生\\enquote{无效操作}且结果为 \\nan{}。",
     "其他特殊值为 $\\operatorname{logb}(\\pm\\infty)=+\\infty$\n和 $\\operatorname{logb}(\\nan{})=\\nan{}$。\n若操作数是元组或 \\nan{}，\n则发生\\enquote{无效操作}且结果为 \\nan{}。"),
    # max,min
    ("对每个 \\meta{浮点表达式} 求值并计算其中最大（最小）值。\n若任一 \\meta{浮点表达式} 为 \\nan{} 或元组，结果\n为 \\nan{}。若任一操作数是元组，发生\\enquote{无效操作}；\n这些运算在其他情况下不引发异常。",
     "对每个 \\meta{浮点表达式} 求值\n并计算其中最大（最小）值。\n若任一 \\meta{浮点表达式} 为 \\nan{} 或元组，\n结果为 \\nan{}。\n若任一操作数是元组，发生\\enquote{无效操作}；\n这些运算在其他情况下不引发异常。"),
    # count
    ("对 \\meta{浮点表达式} 求值（应返回元组）并计数其\n条目。若给出多个操作数或操作数结果\n不是元组，发生\\enquote{无效操作}。",
     "对 \\meta{浮点表达式} 求值（应返回元组）\n并计数其条目。\n若给出多个操作数或操作数结果不是元组，\n发生\\enquote{无效操作}。"),
    # item
    ("对 $\\meta{浮点表达式_1}=t$ 求值（应返回元组），对\n$\\meta{浮点表达式_2}=i$ 求值（应返回整数），并从元组 $t$ 返回第\n$i$ 个条目。索引从最左条目开始为 $1$。",
     "对 $\\meta{浮点表达式_1}=t$ 求值（应返回元组），\n对 $\\meta{浮点表达式_2}=i$ 求值（应返回整数），\n并从元组 $t$ 返回第 $i$ 个条目。\n索引从最左条目开始为 $1$。"),
    ("若整数为负，索引从最右条目开始为 $-1$。\n若第一个操作数的结果不是元组或第二个操作数的结果\n不是整数，函数返回 \\nan{} 且\n发生\\enquote{无效操作}。若只有单个操作数或\n给出多个操作数，函数同样返回 \\nan{} 且\n发生\\enquote{无效操作}。",
     "若整数为负，索引从最右条目开始为 $-1$。\n若第一个操作数的结果不是元组\n或第二个操作数的结果不是整数，\n函数返回 \\nan{} 且发生\\enquote{无效操作}。\n若只有单个操作数或给出多个操作数，\n函数同样返回 \\nan{} 且发生\\enquote{无效操作}。"),
]

count = 0
for old, new in splits:
    if old in c:
        c = c.replace(old, new)
        count += 1
    else:
        print(f"NOT FOUND: {old[:60]}")

with io.open(f, "w", encoding="utf-8", newline="\n") as fh:
    fh.write(c)
print(f"Applied {count} splits")

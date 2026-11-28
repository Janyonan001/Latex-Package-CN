import io

f = r"C:\Users\jin\DoubaoWork\chats\2026-10-25\new-chat\l3kernel-zh\work\l3fp.dtx\C001.txt"
with io.open(f, "r", encoding="utf-8") as fh:
    c = fh.read()

# 翻译未翻译的段落
old = "first tests whether $1 + 3 > 4$; since this isn't true, the branch\nfollowing |:| is taken, and $2 + 4 > 5$ is compared; since this is\ntrue, the branch before |:| is taken, and everything else is\n(evaluated then) ignored.  That allows testing for various cases in\na concise manner, with the drawback that all computations are made\nin all cases."
new = "首先测试 $1 + 3 > 4$；由于这不成立，取\n|:| 之后的分支，并比较 $2 + 4 > 5$；\n由于这成立，取 |:| 之前的分支，\n其他所有内容（被求值后）被忽略。\n这允许以简洁方式测试各种情况，\n缺点是所有计算在所有情况下都进行。"
c = c.replace(old, new)

# 剩余英文占位
repls = {
    "\\meta{operands_n}": "\\meta{操作数_n}",
    "\\meta{operands_i}": "\\meta{操作数_i}",
    "\\meta{relation_i}": "\\meta{关系_i}",
    "\\meta{operand_{i+1}}": "\\meta{操作数_{i+1}}",
    "两个 \\meta{operands}": "两个 \\meta{操作数}",
    "所有 \\meta{operands}": "所有 \\meta{操作数}",
    "计算两个 \\meta{operands}": "计算两个 \\meta{操作数}",
}
for k, v in repls.items():
    c = c.replace(k, v)

with io.open(f, "w", encoding="utf-8", newline="\n") as fh:
    fh.write(c)
print("Done")

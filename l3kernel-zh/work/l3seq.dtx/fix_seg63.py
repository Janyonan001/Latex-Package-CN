import re

lines = [
r"\end{macro}",
r"\end{macro}",
"",
r"\subsection{使用序列}",
"",
r"\begin{macro}[EXP]{\seq_use:Nnnn, \seq_use:cnnn}",
r"\begin{macro}[EXP]",
r"{\@@_use:NNnNnn, \@@_use_setup:w, \@@_use:nwwwwnwn, \@@_use:nwwn}",
r"\begin{macro}[EXP]{\seq_use:Nn, \seq_use:cn}",
r"一般说明见 \cs{clist_use:Nnnn}。主要",
r"区别在于我们使用 \cs{@@_item:n} 作为分隔符而不是",
r"逗号。我们还需要在各处添加 \cs{@@_item:n} 和",
r"\cs{s_@@}。",
]

assert len(lines) == 13, "expected 13, got %d" % len(lines)

p = "C001.txt"
with open(p, "r", encoding="utf-8") as f:
    txt = f.read()
newblock = "###SEG 0063###\n" + "\n".join(lines) + "\n"
txt2 = re.sub(r"###SEG 0063###.*?(?=###SEG 0064###)", lambda m: newblock, txt, flags=re.S)
with open(p, "w", encoding="utf-8", newline="\n") as f:
    f.write(txt2)
print("done, lines:", len(lines))

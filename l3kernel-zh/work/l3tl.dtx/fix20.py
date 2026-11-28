import pathlib
p = pathlib.Path('C001.txt')
text = p.read_text(encoding='utf-8')
old = r'\end{variable>' + '\n' + r'###SEG 0021###'
new = r'''\end{variable}

\begin{variable}{\g_tmpa_tl, \g_tmpb_tl}
用于全局赋值的临时记号列表。
内核代码从不使用
它们，
因此可安全用于任何
\LaTeX3 定义的
函数。然而，它们可能被其他非内核
代码覆盖，因此只应用于短期存储。
\end{variable}

\end{documentation}

\begin{implementation}

\section{\pkg{l3tl} 实现}
###SEG 0021###'''
print('found:', old in text)
text = text.replace(old, new, 1)
p.write_text(text, encoding='utf-8', newline='')

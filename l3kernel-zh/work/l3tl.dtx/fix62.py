import pathlib
p = pathlib.Path('C001.txt')
text = p.read_text(encoding='utf-8')
old = r'''|?!| 之后的材料保留，使空测试返回
###SEG 0062###
\texttt{假}。
\end{macro>'''
new = r'''|?!| 之后的材料保留，使空测试返回
\texttt{假}。
###SEG 0062###
\end{macro>'''
print('found:', old in text)
text = text.replace(old, new, 1)
p.write_text(text, encoding='utf-8', newline='')

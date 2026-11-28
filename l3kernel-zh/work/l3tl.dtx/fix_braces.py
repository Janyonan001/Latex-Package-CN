import pathlib, re
p = pathlib.Path('C001.txt')
text = p.read_text(encoding='utf-8')
# Fix missing closing brace
n1 = text.count(r'\end{macro>')
text = text.replace(r'\end{macro>', r'\end{macro}')
n2 = text.count(r'\end{variable>')
text = text.replace(r'\end{variable>', r'\end{variable}')
n3 = text.count(r'\end{implementation>')
text = text.replace(r'\end{implementation>', r'\end{implementation}')
n4 = text.count(r'\end{quote>')
text = text.replace(r'\end{quote>', r'\end{quote}')
p.write_text(text, encoding='utf-8', newline='')
print(f'fixed macro: {n1}, variable: {n2}, implementation: {n3}, quote: {n4}')

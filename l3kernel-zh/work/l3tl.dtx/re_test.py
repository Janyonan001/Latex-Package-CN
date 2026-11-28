import re
r = re.compile(r'\\(begin|end)\{([A-Za-z*]+)\}')
print(r.findall(r'\end{macro}'))
print(r.findall(r'\begin{variable}{\c_empty_tl}'))

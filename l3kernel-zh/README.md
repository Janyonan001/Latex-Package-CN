# 编译方法
- xelatex -interaction=nonstopmode  source3-zh.tex
- makeindex -s gind.ist -o source3-zh.ind source3-zh.idx 
- xelatex -interaction=nonstopmode  source3-zh.tex
- xelatex -interaction=nonstopmode  source3-zh.tex
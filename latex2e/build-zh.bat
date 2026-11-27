@echo off
REM 一键编译 source2e-zh.tex（LaTeX2e 内核源码 中文版）
REM 在本目录 (F:\latex2e-develop\base\doc) 下运行
setlocal
set TEXINPUTS=.\zh\;..\;.;

echo === Pass 1: xelatex ===
xelatex -interaction=nonstopmode source2e-zh.tex
if errorlevel 1 echo [警告] Pass1 有错误，请查看 source2e-zh.log

echo === makeindex: 索引 ===
makeindex -s source2e-zh.ist source2e-zh.idx

echo === makeindex: 修订历史 ===
makeindex -s gglo.ist -o source2e-zh.gls source2e-zh.glo

echo === Pass 2: xelatex ===
xelatex -interaction=nonstopmode source2e-zh.tex

echo === Pass 3: xelatex ===
xelatex -interaction=nonstopmode source2e-zh.tex

echo === 完成：source2e-zh.pdf ===
endlocal

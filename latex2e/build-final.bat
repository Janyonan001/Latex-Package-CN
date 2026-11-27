@echo off
cd /d F:\latex2e-develop\base\doc
set TEXINPUTS=.\zh\;..\;.;
xelatex -interaction=nonstopmode source2e-zh.tex > build-console.txt 2>&1
echo DONE EXIT=%ERRORLEVEL% >> build-console.txt

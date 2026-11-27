@echo off
REM ============================================
REM  PGF/TikZ 中文手册一键编译（含索引）
REM  流程: lualatex -> makeindex -> lualatex x2
REM ============================================
REM cd /d F:\pgf
cd /d "%~dp0"
set PATH=C:\texlive\2026\bin\windows;%PATH%
echo [1/4] lualatex 第一遍 ...
lualatex -interaction=nonstopmode -halt-on-error pgfmanual.tex
echo [2/4] makeindex 生成索引 ...
makeindex -s pgfmanual.ist pgfmanual.idx
echo [3/4] lualatex 第二遍 ...
lualatex -interaction=nonstopmode -halt-on-error pgfmanual.tex
echo [4/4] lualatex 第三遍 ...
lualatex -interaction=nonstopmode -halt-on-error pgfmanual.tex
echo 完成！请检查 pgfmanual.pdf 与日志。
pause
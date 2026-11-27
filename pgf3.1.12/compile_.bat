@echo off
REM ============================================
REM  PGF/TikZ 中文手册一键编译（含索引）
REM ============================================

cd /d "%~dp0"

set "PATH=C:\texlive\2026\bin\windows;%PATH%"

echo [1/4] lualatex 第一遍 ...
lualatex -interaction=nonstopmode -halt-on-error pgfmanual.tex
if %ERRORLEVEL% neq 0 goto :error

echo [2/4] makeindex 生成索引 ...
REM 注意：如果报错，请尝试将 makeindex 换成 xindy
makeindex -s pgfmanual.ist pgfmanual.idx
if %ERRORLEVEL% neq 0 goto :error

echo [3/4] lualatex 第二遍 ...
lualatex -interaction=nonstopmode -halt-on-error pgfmanual.tex
if %ERRORLEVEL% neq 0 goto :error

echo [4/4] lualatex 第三遍 ...
lualatex -interaction=nonstopmode -halt-on-error pgfmanual.tex
if %ERRORLEVEL% neq 0 goto :error

echo 完成！请检查 pgfmanual.pdf 与日志。
pause
exit /b 0

:error
echo 编译过程中出现错误，请查看 .log 文件排查。
pause
exit /b %ERRORLEVEL%
@echo off
setlocal
set "DIR=E:\beamer\doc"
if not exist "%DIR%" (
    echo 目录不存在：%DIR%
    pause
    exit /b
)
echo 正在清理 %DIR% 的 LaTeX 中间文件...
del /q "%DIR%\*.aux"
del /q "%DIR%\*.log"
del /q "%DIR%\*.out"
del /q "%DIR%\*.nav"
del /q "%DIR%\*.snm"
del /q "%DIR%\*.toc"
del /q "%DIR%\*.vrb"
del /q "%DIR%\*.bbl"
del /q "%DIR%\*.blg"
del /q "%DIR%\*.idx"
del /q "%DIR%\*.ind"
del /q "%DIR%\*.ilg"
del /q "%DIR%\*.gls"
del /q "%DIR%\*.glo"
del /q "%DIR%\*.glg"
del /q "%DIR%\*.fls"
del /q "%DIR%\*.fdb_latexmk"
del /q "%DIR%\*.synctex.gz"
del /q "%DIR%\*.dvi"
del /q "%DIR%\*.bcf"
del /q "%DIR%\*.run.xml"
echo 清理完成，仅保留 tex 和 pdf 文件
pause

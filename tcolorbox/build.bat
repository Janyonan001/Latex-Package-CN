@echo off
cd /d "%~dp0"

REM %~dp0：当前脚本所在的目录路径（带盘符和结尾反斜杠）
REM cd /d：切换驱动器 + 目录，确保后续相对路径都基于脚本所在目录，而不是调用者的工作目录

echo === Pass 1: xelatex ===
xelatex -shell-escape -interaction=nonstopmode tcolorbox.tex

echo === biber ===
biber tcolorbox

echo === Pass 2: xelatex ===
xelatex -shell-escape -interaction=nonstopmode tcolorbox.tex

echo === Pass 3: xelatex ===
xelatex -shell-escape -interaction=nonstopmode tcolorbox.tex

echo === makeindex ===
makeindex tcolorbox.idx

echo === Pass 4: xelatex ===
xelatex -shell-escape -interaction=nonstopmode tcolorbox.tex

echo === Pass 5: xelatex ===
xelatex -shell-escape -interaction=nonstopmode tcolorbox.tex

echo.
echo === Done! Output: tcolorbox.pdf ===
pause

# pgfmanual3.1.12使用手册
这是pgfmanual3.1.12手册的中文译本

手册翻译：金永权，夏邑县第一高级中学

**编译方法：**
- 第一遍：`lualatex -interaction=nonstopmode -halt-on-error pgfmanual.tex`

- 第二遍：`makeindex -s pgfmanual.ist pgfmanual.idx`

- 第三遍：`lualatex -interaction=nonstopmode -halt-on-error pgfmanual.tex`

- 第四遍：`lualatex -interaction=nonstopmode -halt-on-error pgfmanual.tex`

或直接使用批处理文件`compile.bat`一键运行，执行编译工作。`compile-with-index.bat`也是
完成同样的工作。
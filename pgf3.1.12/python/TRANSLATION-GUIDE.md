# PGF/TikZ 手册中文翻译规范与术语表

本文件是 F:\pgf 下 pgfmanual-en-*.tex 各章节文件翻译成中文时必须遵守的
硬性规范。所有参与翻译的代理/人员必须完整阅读本文件后再动手。

## 0. 总体目标

把 PGF/TikZ 官方手册（英文）翻译为简体中文，同时保证：
- 翻译后文件仍可被 lualatex 正常编译（TeX Live 2026 + ctex）
- LaTeX 命令、代码示例、文档结构 100% 保持不变

## 1. 绝对禁止修改的内容（保持原样逐字复制）

1. 所有 LaTeX 命令本身，如 `\section`、`\pgfname`、`\tikzname`、`\emph`、
   `\texttt`、`\label`、`\ref`、`\index`、`\pgfkeys` 等（命令名不翻译；
   命令参数中的标题/正文可以翻译，见 §2）。
2. 所有 `codeexample`、`verbatim`、`lstlisting` 环境**内部**的全部内容
   （代码示例、命令序列、输出等）。即使内部有英文注释文字，也保持原样。
3. 所有标签（label）名称：`\label{section-xxx}`、`\ref{...}`、`\pageref{...}`
   的引用 ID 绝不改动，否则交叉引用断裂。
4. 所有 URL 与文件路径：`\href{...}`、`\url{...}`、`\includegraphics{...}`
   的参数保持原样。
5. 所有数学模式内容：`$...$`、`\[...\]`、`equation` 等环境内的内容原样保留。
6. `\index{...}` 索引条目的命令/键名部分保持原样；纯分类文字可译为中文
   （如 `Page layouts!` → `页面布局!`），但以 `\protect\texttt{...}` 包裹的
   命令名必须原样保留。
7. 环境名与结构：`\begin{...}` / `\end{...}` 配对及参数保持原样
   （如 `\begin{command}{...}` 的参数保持原样）。
8. 条目标题里的命令签名（如 `\begin{command}{\pgfkeyssetvalue\marg{...}}`）
   中 `\marg`、`\oarg` 等宏与命令名保持原样；`\marg`/`\oarg` 花括号内的
   参数描述（如 `{full key}`）可以翻译为中文（如 `{完整键}`）。
9. 控制序列后的空格处理：`\tikzname\` 末尾的反斜杠加空格是 TeX 语法，
   不得删除；中文紧跟其后即可（xeCJK 会自动处理中西文间距）。
10. 文件开头的版权注释（`% Copyright ...`）保持原样。
11. **【重要】命令终止符与全角标点**：`\tikzname\`、`\pgfname\`、`\LaTeX\`
    等命令末尾的 `\`（反斜杠加空格用于终止命令名）如果后面紧跟的是全角
    标点（`，。：；？！、“”（）`）或汉字，必须删除该 `\` 或改为 `{}`，
    例如 `\tikzname\，` 必须写成 `\tikzname，` 或 `\tikzname{}，`；
    `\tikzname\ 中文`（带空格）可保留原样。若 `\` 后紧跟 ASCII 字母则必须
    保留 `\`（如 `\tikzname\ is`）。

## 2. 需要翻译的内容

1. 章节标题：`\section{Introduction}` → `\section{简介}`；
   `\subsection{...}`、`\part{...}` 同理（part 标题在 main-body.tex 中）。
2. 正文叙述段落：完整翻译为简体中文，保持原段落结构（空行、缩进）。
3. `description` / `enumerate` / `itemize` 环境中的条目内容；
   `\item[标签：]` 的标签文字可翻译（如 `\item[系统层：]`）。
4. 条目环境（command/key/style/handler/option/environment 等）中对命令
   的解释说明文字。
5. `\emph{...}` 内的文字、强调内容翻译为中文（保留 `\emph` 命令）。
6. `codeexample` 等环境**外**、正文中的行内代码引用 `|...|` 之外的文字。
   `|...|` 内的代码不翻译，但可调整前后中文连接文字。
7. 索引分类名（§1.6）：`\index{Page layouts!...}` 可译为
   `\index{页面布局!...}`。

## 3. 术语表（必须统一使用，不得随意改译）

| 英文 | 中文 | 说明 |
|---|---|---|
| tikzname / TikZ | TikZ | `\tikzname` 命令原样保留 |
| pgfname / PGF | PGF | `\pgfname` 命令原样保留 |
| coordinate | 坐标 | |
| coordinate system | 坐标系 | |
| path | 路径 | |
| node | 节点 | |
| anchor | 锚点 | |
| scope | 作用域 | |
| picture | 图片 | pgfpicture → PGF 图片 |
| layer | 层 | basic layer → 基础层；system layer → 系统层 |
| frontend | 前端 | |
| driver | 驱动程序 | |
| key | 键 | |
| key--value | 键--值 | |
| value | 值 | |
| style | 样式 | |
| option | 选项 | |
| handler | 处理器 | key handler → 键处理器 |
| handler | 处理器 | |
| decoration | 装饰 | decoration engine → 装饰引擎 |
| shading | 渐变 | |
| transparency | 透明度 | |
| animation | 动画 | |
| matrix | 矩阵 | |
| graph | 图 | graph drawing → 图的绘制/图布局 |
| plot | 绘图 | 或 曲线图，按语境 |
| arrow | 箭头 | arrow head → 箭头头部 |
| shape | 形状 | |
| library | 库 | |
| tutorial | 教程 | |
| guideline | 指南 | |
| bounding box | 边界框 | |
| current point | 当前点 | |
| control point | 控制点 | |
| Bézier curve | 贝塞尔曲线 | |
| label | 标签 | 按语境：标签/标注 |
| environment | 环境 | |
| command | 命令 | |
| package | 宏包 | |
| module | 模块 | |
| engine | 引擎 | |
| typeset | 排版 | |
| render | 渲染 | |
| grid | 网格 | |
| circle | 圆 | |
| rectangle | 矩形 | |
| ellipse | 椭圆 | |
| line width | 线宽 | |
| fill | 填充 | |
| draw | 绘制 | |
| rotate | 旋转 | |
| scale | 缩放 | |
| shift | 平移 | |
| transform | 变换 | |
| snapshot | 快照 | |
| externalization | 外部化 | |
| visualizer | 可视化器 | data visualization → 数据可视化 |
| axis | 轴 | |
| legend | 图例 | |
| stylesheet | 样式表 | |
| attribute | 属性 | |
| object (OO) | 对象 | |
| class | 类 | |
| method | 方法 | |
| register | 寄存器 | |
| parser | 解析器 | |
| algorithm | 算法 | |
| layout | 布局 | |
| layered | 分层 | |
| force | 力 | force-based → 基于力的 |
| circular | 环形 | |
| routing | 布线 | edge routing → 边布线 |
| binding | 绑定 | binding layer → 绑定层 |
| display layer | 展示层 | |
| algorithm layer | 算法层 | |
| binding layer | 绑定层 | |
| calendar | 日历 | |
| automaton | 自动机 | |
| petri net | Petri 网 | |
| mindmap | 思维导图 | |
| chain | 链 | |
| circuit | 电路 | |
| fadings | 淡出/渐隐 | 库名保留英文 |
| shadows | 阴影 | |
| patterns | 图案 | pattern → 图案/填充图案 |
| spy | 放大镜/间谍 | 库名保留英文 |
| turtle | 海龟 | turtle graphics → 海龟绘图 |
| profiler | 性能分析器 | |
| RDF | RDF | 保留 |
| fpu | 浮点单元 | 保留 fpu 名称 |
| fixed point | 定点 | fixedpointarithmetic → 定点运算 |
| lindenmayer system | L-系统 | l-system |
| calendar | 日历 | |
| page layout | 页面布局 | |
| page style | 页面样式 | |
| watermark | 水印 | |
| utility | 实用工具 | utility package → 实用宏包 |
| preamble | 前言 | |
| document class | 文档类 | |
| typeset | 排版 | |
| version | 版本 | |

## 4. 语言风格

1. 简体中文，使用全角标点（，。：；？！“”‘’（）——）。
2. 术语按 §3 统一；首次出现可附英文原文（如“坐标（coordinate）”），
   之后不再重复。
3. 保持原文语气：教程部分亲切、说明部分严谨。
4. 中文与英文/代码之间：直接相连即可，xeCJK 自动加间距，不要手工加空格。
5. 数学公式前后的中文标点按中文习惯（公式前用逗号或句号）。

## 5. 质量控制（每文件翻译后自检）

1. `\begin` 与 `\end` 配对数目一致。
2. 花括号 `{` `}` 配对数目一致（排除 verbatim/codeexample 内部）。
3. 所有 `\label` 名称原样保留。
4. 未改动任何 codeexample/verbatim 内部内容。
5. 文件保存为 UTF-8（无 BOM）编码。

## 6. 编译验证方式（可选，但推荐）

在 F:\pgf 下执行：
```
set PATH=C:\texlive\2026\bin\windows;%PATH%
lualatex -interaction=nonstopmode -halt-on-error pgfmanual.tex
```
当前 preamble 已启用 `\includeonly{pgfmanual-en-introduction}` 可用于
快速验证。翻译完一批文件后，把该 includeonly 更新为相应文件即可局部验证。

# codeexample 宏包使用说明

> 版本：v1.3（2026/10/26）
> 文件：`codeexample.sty`（与本文档同目录）
> 来源：从 PGF/TikZ 手册宏引擎 `pgfmanual-en-macros.tex` 中提取的 `codeexample` 环境独立宏包

---

## 1. 功能概览

`codeexample` 环境是 PGF/TikZ 手册排版示例代码的标准工具。它在一个环境中同时完成三件事：

1. **显示**代码（带 TikZ/pgfkeys **彩色语法高亮**：控制序列蓝色、键名/键值绿色、坐标点紫色、普通文本灰黑色，浅紫底框）；
2. **执行**代码（把结果渲染成图形/文本，浅黄色底框）；
3. 按内容宽度自动决定**布局**：内容窄时代码与结果左右并排，内容宽时代码在上、结果在下。

```
\begin{codeexample}[]
\tikz \draw (0,0) -- (1,1);
\end{codeexample}
```

---

## 2. 安装与加载

### 2.1 文件位置

**v1.3 起宏包已完全自包含**：语法高亮解析器（prettyprinter）与 PDF 自动交叉引用（pdflinks）已直接内联进 `codeexample.sty`，**不再需要** `pgfmanual.code.tex` / `pgfmanual.prettyprinter.code.tex` / `pgfmanual.pdflinks.code.tex` 三个支持文件。只需要：

```
F:\pgf\tex\latex\pgf\doc\
└── codeexample.sty              ← 本宏包（使用 \usepackage{codeexample} 加载）
```

### 2.2 编译路径设置

把宏包所在目录加入输入路径即可（PowerShell）：

```powershell
$env:TEXINPUTS = "F:\pgf\tex\latex\pgf\doc;F:\pgf\tex//;;"
```

（若系统 TeX Live 已安装 pgf/tikz，只需 `$env:TEXINPUTS = "F:\pgf\tex\latex\pgf\doc;;"`。）

### 2.3 自动加载的依赖

宏包自动加载：`tikz`（含 pgfkeys/pgffor/pgfutil）、`xcolor`、`graphicx`、`hyperref`、`calc`。

语法高亮与自动交叉引用代码已内联（v1.3），**不再依赖任何外部支持文件**；`\pgfplots@warning` 也已由宏包补齐（prettyprinter 用到但 pgfplots 未被加载）。

### 2.4 编译引擎

- `pdflatex` / `xelatex` / `lualatex` 均可；
- 中文文档建议 `xelatex`（或 `lualatex`）+ `ctex` 宏包；
- 需要 e-TeX 扩展（宏包用到了 `\scantokens`、`\dimexpr`），所有主流 TeX Live 发行版均满足。

---

## 3. 基本用法

### 3.1 语法

```latex
\begin{codeexample}[选项列表]
代码内容
\end{codeexample}
```

### 3.2 重要：方括号 `[]` 必填

环境的参数形式为 `\def\codeexample[#1]`——**方括号是必填参数，不是可选参数**。即使不使用任何选项也必须写 `[]`：

```latex
\begin{codeexample}[]      % 正确：空选项
...
\end{codeexample}

\begin{codeexample}        % 错误：缺少 [] 会报 "Use of \codeexample doesn't match its definition"
...
\end{codeexample}
```

### 3.3 选项的语法

选项列表是逗号分隔的**键值对**（pgfkeys 语法），可多行书写：

```latex
\begin{codeexample}[
  width=6cm,
  preamble={\usetikzlibrary{positioning}},
]
...
\end{codeexample}
```

每个选项的形式：`键=值`（如 `width=5cm`）或裸开关（如 `code only`）。

---

## 4. 选项（键参数）详解

所有键位于 `/codeexample` 键路径下。每个环境的选项通过 `every codeexample` 默认样式 + 本次选项依次应用，因此**不写任何选项时**实际生效的是：

```
width=4cm+7pt, tikz syntax=true
```

### 4.1 选项总览表

| 选项 | 取值 | 默认 | 作用 |
|---|---|---|---|
| `width` | 尺寸（如 `5cm`、`4cm+7pt`） | `4cm+7pt` | 图形/结果区域的宽度 |
| `graphic` | 颜色名 | 浅黄 rgb(0.96,0.96,0.8) | 结果区背景色 |
| `code` | 颜色名 | 浅紫 rgb(0.9,0.9,1) | 代码区背景色 |
| `execute code` | `true`/`false` | `true` | 是否执行代码 |
| `hidden` | `true`/`false` | `false` | 只执行不显示代码 |
| `code only` | 裸开关 | 关 | 只显示代码、不执行 |
| `setup code` | 裸开关 | 关 | 只把代码"准备好"供后续使用，不显示 |
| `multipage` | 裸开关 | 关 | 长代码列表跨页排版 |
| `pre` | TeX 代码 | 空 | 执行代码前插入的内容 |
| `post` | TeX 代码 | 空 | 执行代码后插入的内容 |
| `render instead` | TeX 内容 | 空 | 用指定内容代替代码执行结果 |
| `preamble` | TeX 代码 | 空 | 显示在代码框上方的"库加载提示"（小字），**不执行** |
| `from file` | 文件名 | 无 | 从外部文件读取代码 |
| `tikz syntax` | `true`/`false` | `true` | 启用 TikZ 语法高亮 |
| `leave comments` | 裸开关 | 关 | 保留并显示 `%` 注释行 |
| `tabsize` | 整数 | `0` | 制表符替换为空格数（0 表示不处理） |
| `ignorespaces` | 裸开关 | 关 | 忽略代码行首空格 |
| `vbox` | 裸开关 | 关 | 执行结果放入 vbox（宽度撑满行宽） |
| `animation list` | 时间列表 | 空 | 动画快照的时间点列表 |
| `animation pre` | TeX 代码 | 空 | 动画快照前插入的内容 |
| `animation post` | TeX 代码 | 空 | 动画快照后插入的内容 |
| `animation scale` | 数字 | `.5` | 动画快照缩放比例 |
| `animation bb` | 坐标 | 无 | 动画边界框 |
| `typeset listing` | 代码 | prettyprinter 默认 | 定制代码列表的排版方式 |

> 注：默认背景色由宏包内部 `\definecolor` 定义（`graphicbackground` 浅黄、`codebackground` 浅紫），`graphic`/`code` 选项覆盖这些颜色。

### 4.2 布局类选项

#### `width=<尺寸>`
设置**结果区宽度**。值可以是任意 TeX 尺寸表达式（宏包内部用 `\dimexpr` 求值，无需 calc 宏包参与）：

```latex
\begin{codeexample}[width=5cm]
\begin{tikzpicture} ... \end{tikzpicture}
\end{codeexample}
```

宽度影响布局：结果比 `width` 窄时**代码与结果并排**；比 `width` 宽时**代码在上、结果在下**。

#### `graphic=<颜色>` / `code=<颜色>`
分别覆盖结果区/代码区的背景色：

```latex
\begin{codeexample}[graphic=white, width=0pt]
...   % 白色结果底、结果区仅占 0pt 宽
\end{codeexample}
```

#### `vbox`
把执行结果放在 `\vbox` 中（`\hsize=\linewidth-6pt`），适用于结果是多行内容、希望撑满行宽的场景：

```latex
\begin{codeexample}[vbox,ignorespaces,preamble={\usepackage{pgfcalendar}}]
...
\end{codeexample}
```

#### `multipage`
代码与结果很长时可跨页排版（关闭并排布局），配合 `pre`/`post` 使用。

### 4.3 执行类选项

#### `code only`
**最常用选项之一**。只显示代码、不执行（等价 `execute code=false`），适合展示命令/键值语法本身而非绘图效果：

```latex
\begin{codeexample}[code only]
\pgfkeys{/tikz/color=blue}
\end{codeexample}
```

#### `execute code=<true|false>`
显式控制是否执行。

#### `hidden`
执行代码但不显示代码文本（结果可见）。

#### `setup code`
代码"只设置不显示"——代码内容会先被保存，在**文档之后的环境**里通过已定义的内容生效。典型用于先定义样式再展示：

```latex
\begin{codeexample}[setup code,hidden]
\pgfkeys{/tikz/foo/.style={draw=red}}
\end{codeexample}
```

#### `pre=<内容>` / `post=<内容>`
在执行结果前后插入 TeX 内容。常与 `multipage`、动画组合使用。

#### `render instead=<内容>`
不执行代码，直接用给定内容作为结果区渲染。

#### `preamble=<代码>`
以缩小字体显示在代码框上方的**提示性代码**，告诉读者"这段示例需要预先加载哪些库/宏包"。**注意：该选项只显示、不执行**——`\usetikzlibrary` 等必须在**文档导言区**全局加载（PGF 手册本就是在文档级 `\usetikzlibrary{...}` 加载全部常用库后，再用本选项作提示）：

```latex
% 文档导言区（真正生效的地方）
\usetikzlibrary{positioning,arrows.meta}

% 正文示例（preamble 只显示提示）
\begin{codeexample}[preamble={\usetikzlibrary{positioning,arrows.meta}}]
\begin{tikzpicture}
  \node (a) {起点};
  \node[right=1.5cm of a] (b) {终点};
  \draw[-Stealth] (a) -- (b);
\end{tikzpicture}
\end{codeexample}
```

#### `from file=<文件名>`
从外部文件读取代码内容代替环境体内的文本（配合 `\opensource` 机制）：

```latex
\begin{codeexample}[from file={example.txt}]
% 环境体内容会被文件内容替换（此处可留空）
\end{codeexample}
```

> 注意：上游手册此键存在组平衡缺陷（`\end{codeexample}` 与 `\begin` 组不匹配，报 `\begin{document} ended by \end{codeexample}`）；本宏包已修复（见 §6.2 第 3 条），可直接使用。

### 4.4 语法高亮类选项

#### `tikz syntax=<true|false>`
是否启用 TikZ/pgfkeys 语法高亮（默认 `true`）。展示非 TikZ 代码（如纯 LaTeX 命令序列）时可关闭：

```latex
\begin{codeexample}[code only, tikz syntax=false]
\pgfkeys{/pgf/plot/gnuplot={...}}
\end{codeexample}
```

#### `leave comments`
默认代码中的 `%` 注释在列表里被隐藏；此选项保留并显示注释行。

#### `tabsize=<整数>`
把代码中的制表符替换为指定数量的空格（用于缩进对齐）。默认 `0` 表示不处理。

#### `ignorespaces`
忽略代码内容行首的空格。

### 4.5 动画类选项（高级）

PGF 动画手册使用。参数含义：

- `animation list=<逗号分隔的时间列表>`，如 `{0.5,1,1.5}`
- `animation pre` / `animation post`：每个快照前后插入的内容
- `animation scale=<数字>`：快照缩放（默认 `0.5`）
- `animation bb=<坐标>`：设置快照边界框（`\useasboundingbox[clip] <坐标>`）

### 4.6 内部/高级定制

- `typeset listing=<代码>`：完全接管代码列表的排版（参数是带特殊 catcode 的完整环境内容，仅高级用户使用）；
- `every codeexample`：所有环境的默认样式键，可在文档导言区重新定义以全局修改默认值：

```latex
\pgfqkeys{/codeexample}{every codeexample/.style={width=6cm, tikz syntax=false}}
```

---

## 5. 手册中的典型用法模式

以下是 PGF 手册正文（`pgfmanual-en-*.tex`）中的真实用法汇总：

| 模式 | 示例 | 用途 |
|---|---|---|
| 空选项 | `\begin{codeexample}[]` | 最常见：显示+执行 TikZ 代码 |
| code only | `\begin{codeexample}[code only]` | 只展示代码 |
| 加载库提示 | `\begin{codeexample}[preamble={\usetikzlibrary{3d}}]` | 代码框上方显示库加载提示（库需文档级加载） |
| 定制宽度 | `\begin{codeexample}[width=7cm]` | 控制结果区宽度 |
| 组合 | `\begin{codeexample}[code only, tikz syntax=false]` | 展示非 TikZ 语法 |
| 组合 | `\begin{codeexample}[code only, setup code]` | 展示+供后续使用 |
| 组合 | `\begin{codeexample}[setup code, hidden]` | 只定义不展示 |
| 组合 | `\begin{codeexample}[vbox,ignorespaces,preamble={\usepackage{pgfcalendar}}]` | 多行结果+忽略缩进+加载包 |
| 背景色 | `\begin{codeexample}[graphic=white,width=0pt]` | 白色结果底 |

---

## 6. 编译与常见问题

### 6.1 常见错误

| 错误信息 | 原因 | 解决 |
|---|---|---|
| `Use of \codeexample doesn't match its definition` | 缺少方括号 | 写 `\begin{codeexample}[]`（或带选项） |
| 高亮缺失/纯文本代码框 | 宏包版本过旧（<v1.3）或支持文件路径问题 | 升级到 v1.3（自包含）；v1.3 前需确认三个 `pgfmanual.*.code.tex` 文件可用 |

> v1.3 起宏包自包含，不再存在"`pgfmanual.code.tex not found`"一类问题。

### 6.2 与手册环境的差异（修复说明）

手册正文能编译，但依赖其 preamble 中加载的 `calc` 宏包掩盖了两个 TeX 固有陷阱。独立宏包已用 `\dimexpr` 修复（代码中有 `[ADAPT]` 标记），**不再依赖 calc 加载时序**：

1. `\code@width` 原为 `\linewidth-12pt-\codeexamplewidth`——TeX 维度赋值中**内部维度不能作为加减链的后续项**，窄内容默认执行会报 `Missing number`；改用 `\dimexpr\linewidth-12pt-\codeexamplewidth\relax`。
2. `width/.code` 原为 `\setlength\codeexamplewidth{#1}`——原生 `\setlength` 不解析算术表达式 `4cm+7pt`，会静默把 `+7pt` 当文本输出；改用 `\dimexpr#1\relax`。
3. **`from file` 键的组平衡修复**：上游 `\do@codeexamplefromfile` 直接调用 `\endofcodeexample`，源码级 `\end{codeexample}` 不会被正常路径的抓取机制吞掉；等 LaTeX 的 `\end` 处理它时，环境的组已被 `\endofcodeexample` 尾部关掉，`\@currenvir` 已恢复为 `document`，报 `LaTeX Error: \begin{document} ended by \end{codeexample}`。PGF 手册自身从不使用 `from file`，故上游未暴露。宏包已把尾随的 `\endcodeexample` 临时改为自恢复的 no-op（`\let\codeexample@orig@endcodeexample` + `\codeexample@fromfile@endcodeexample`），使其先通过 `\@checkend` 再以 `\endgroup` 补关 `\begin` 组（代码 `[ADAPT]` 标记，已编译验证：`from file` 示例正常执行渲染）。
4. **v1.3 内联支持文件（自包含）**：`pgfmanual.code.tex` / `pgfmanual.prettyprinter.code.tex` / `pgfmanual.pdflinks.code.tex` 的内容（约 1600 行）按原顺序内联进宏包，置于 `\makeatletter` 区域内。这带来两个改进：① 不再依赖外部支持文件；② pdflinks 的 `@`-内部宏（`\@filesw`、`\@auxout`）真正生效——v1.2 及以前以 `\input` 方式在 `\makeatletter` 之外加载，`\if@filesw` 等被解析为其他含义，**自动交叉引用的 aux 标签写入静默失效**（已用 `\pgfmanualpdflabel` 测试验证 v1.3 写入 `pgfd@lbl@...` 成功）。另为 prettyprinter 补齐 `\pgfplots@warning`（上游用它但宏包未加载 pgfplots）。

### 6.3 中文文档示例

```latex
\documentclass{article}
\usepackage{ctex}
\usepackage{codeexample}
\usetikzlibrary{positioning}   % 库在文档导言区加载（preamble 选项只是提示）

\begin{document}

\begin{codeexample}[]
\tikz \draw[thick,blue] (0,0) -- (2,1);
\end{codeexample}

\begin{codeexample}[preamble={\usetikzlibrary{positioning}}]
\begin{tikzpicture}
  \node (a) {起点};
  \node[right=1cm of a] (b) {终点};
  \draw[->] (a) -- (b);
\end{tikzpicture}
\end{codeexample}

\end{document}
```

---

## 7. 版权与来源

- 环境代码版权：2019 by Till Tantau（PGF/TikZ 手册作者）；
- 提取范围：`pgfmanual-en-macros.tex` 第 16-18、1517-1653、1654-1872、1892-1943 行；
- v1.3 起内联支持文件：`pgfmanual.code.tex`、`pgfmanual.prettyprinter.code.tex`（Christian Feuersänger，GPL）、`pgfmanual.pdflinks.code.tex`（Till Tantau / Christian Feuersänger）；
- 许可：LPPL 1.3 / GNU FDL / GNU GPL（见 PGF 发行版 `doc/generic/pgf/licenses/LICENSE`）；
- 独立化改动均以 `[ADAPT]` 标记于宏包代码内。

---

## 8. 效果示例

下图是 `codeexample` 环境各种选项的实际渲染效果（`xelatex + ctex` 编译，源文件见同目录 `codeexample-效果示例.tex`）：

![codeexample 环境高亮效果示例](codeexample-效果示例.png)

图中 7 个场景与选项的对应关系：

| 示例 | 选项 | 展示要点 |
|---|---|---|
| 1 | `[]`（默认） | 代码高亮 + 结果并排（窄内容）；代码区浅紫底、结果区浅黄底 |
| 2 | `[]`（宽内容） | 内容超过默认宽度时自动改为**代码在上、结果在下** |
| 3 | `[code only]` | 只显示高亮代码、不执行 |
| 4 | `[preamble={\usetikzlibrary{...}}]` | 代码框上方小字显示库加载提示，结果正常渲染（库由文档级加载） |
| 5 | `[code only, tikz syntax=false]` | 关闭 TikZ 语法高亮（纯文本代码框） |
| 6 | `[width=3cm]` | 定制结果区宽度 |
| 7 | `[graphic=green!10, code=yellow!10]` | 定制结果区/代码区背景色 |

> 高亮配色（默认，v1.2 起真正生效）：**控制序列蓝色、pgfkeys 键名/键值绿色、坐标点紫色、路径操作符黑色、普通符号灰色**、注释黑色斜体。可进一步通过 `/codeexample/prettyprint/...` 键族定制。

### v1.2 修复说明：语法高亮真正生效

v1.1 的代码区文字显示为**统一的灰色**（basecolor），彩色高亮未生效。根因是加载顺序问题：宏包先加载 `pgfmanual.code.tex`（prettyprinter 把 `/codeexample/typeset listing` 设置为 `\pgfmanualprettyprintcode{#1}`），但随后键定义区里保留的 `typeset listing/.code={#1}`（提取自手册 en-macros 键区）**后加载覆盖**了 prettyprinter 的设置，导致代码原样输出。

手册中无此问题是因为其加载顺序相反（`\usepackage{pgfmanual}` 在 en-macros 键定义区之后）。**v1.2 已从键定义区移除 `typeset listing` 键**（代码中 `[ADAPT]` 注释说明），彩色语法高亮恢复正常：`\tikz`/`\draw` 蓝色、`thick`/`blue` 等键值绿色、`(0,0)` 等坐标紫色。

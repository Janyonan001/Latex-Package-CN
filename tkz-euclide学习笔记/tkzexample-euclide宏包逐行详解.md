# `tkzexample-euclide.sty` 逐行代码详解

> 分析对象：`D:\tkz-euclide学习\tkz-euclide学习笔记\tkzexample-euclide.sty`（共 562 行，2026/07/14 v1.45c）
> 说明：本文件是 tkz-euclide 手册工程的“代码 + 图形”示例环境宏包，改自 PGF 手册的 `codeexample` 环境（原作者 Till Tantau），由 Alain Matthes 改造，2026 年版由使用者调整了配色（见 L22 中文注释）。
> 所有结论均在 TeX Live 2026 + xelatex 下实测验证（见文末“实测验证记录”）。

---

## 目录

- [一、这个宏包到底做什么](#一这个宏包到底做什么)
- [二、整体架构：三条代码路径](#二整体架构三条代码路径)
- [三、逐行精讲](#三逐行精讲)
  - [3.1 版权与许可（L1–L22）](#31-版权与许可l122)
  - [3.2 宏包声明与选项（L24–L29）](#32-宏包声明与选项l2429)
  - [3.3 配色定义（L31–L37）](#33-配色定义l3137)
  - [3.4 代码字体、计数器、e-TeX 检查（L39–L46）](#34-代码字体计数器e-tex-检查l3946)
  - [3.5 两个 verbatim 捕获宏（L48–L65）](#35-两个-verbatim-捕获宏l4865)
  - [3.6 `\returntospace`（L67–L76）](#36-returntospacel6776)
  - [3.7 注释的四种处理方式（L78–L88）](#37-注释的四种处理方式l7888)
  - [3.8 盒子、长度、开关（L90–L101）](#38-盒子长度开关l90101)
  - [3.9 `tkzexample` 的键值表（L103–L144）](#39-tkzexample-的键值表l103144)
  - [3.10 默认空宏（L145–L151）](#310-默认空宏l145151)
  - [3.11 `\tkz@result`：排版执行结果（L154–L161）](#311-tkzresult排版执行结果l154161)
  - [3.12 `\tkz@code`：排版代码本体（L163–L212）](#312-tkzcode排版代码本体l163212)
  - [3.13 `\tkz@codesplit`：mdframed 版代码框（L214–L268）](#313-tkzcodesplitmdframed-版代码框l214268)
  - [3.14 `\tkz@codesplitt`：红色代码框（新增，L270–L326）](#314-tkzcodesplitt红色代码框新增l270326)
  - [3.15 自动保存文件的命名规则（L328–L330）](#315-自动保存文件的命名规则l328330)
  - [3.16 `saved` 分支：`tkzexample` 写文件再 `\input`（L332–L384）](#316-saved-分支tkzexample-写文件再-inputl332384)
  - [3.17 默认分支：`tkzexample` 现场捕获（L385–L455）](#317-默认分支tkzexample-现场捕获l385455)
  - [3.18 `tkzltxexample` 的键值表（L457–L487）](#318-tkzltxexample-的键值表l457487)
  - [3.19 默认值与长度盒子（L488–L496）](#319-默认值与长度盒子l488496)
  - [3.20 `tkzltxexample` 环境本体（L498–L531）](#320-tkzltxexample-环境本体l498531)
  - [3.21 `\killienc` 与 `\tkzSavedCode`（L535–L554）](#321-killienc-与-tkzsavedcodel535554)
  - [3.22 尾部（L556–L562）](#322-尾部l556562)
- [四、五个核心机制专题](#四五个核心机制专题)
- [五、键值速查表](#五键值速查表)
- [六、实际用法示例](#六实际用法示例)
- [七、阅读与维护时值得注意的点](#七阅读与维护时值得注意的点)
- [八、实测验证记录](#八实测验证记录)

---

## 一、这个宏包到底做什么

它提供两个“示例环境”，把**LaTeX 源码**和**编译出来的图形**并排（或上下）摆在一起：

| 环境 | 是否执行代码 | 代码文字颜色 | 主要用途 |
|---|---|---|---|
| `tkzexample` | 是（除 `code only`） | `textcodecolor` = `green!50!black`（墨绿） | 手册里“源码 + 效果图”的主体环境 |
| `tkzltxexample` | 否，只排版 | `textcodecolors` = `red!70!black`（酒红） | 只展示 LaTeX 写法（如 `\tikzset{...}`），没有可画的图形 |

外加一个命令 `\tkzSavedCode`：把整个文档里所有 `tkzexample` 的**环境体批量导出成 `.tex` 文件**（不排版），用于“代码与手册分离”。

核心难点在于：**同一段源码既要被“原样排版”（所见即所写），又要被“真正执行”（生成图）**。整个宏包 90% 的代码都在解决这一对矛盾——靠反复改 `catcode`，把源码先变成“死字符”用于显示，再变回“活代码”用于执行。

---

## 二、整体架构：三条代码路径

```
\begin{tkzexample}[键=值,...]                    \begin{tkzltxexample}[键=值,...]
        │                                                  │
   ┌────┴─────┐                                            │
   │ 加载时用了 │                                            │
   │ saved 选项?│                                            │
   └────┬─────┘                                            │
   是 │   │ 否                                             │
      │   └──────────────┐                                  │
      │                  ▼                                  ▼
      │         \find@tkzexample 捕获原文          \find@tkzltxexample 捕获原文
      │         （L48–L55 定义的定界宏）           （L58–L65 定义的定界宏）
      │                  │                                  │
      │         % → 注释吞掉 → \code@temp                  % → 当普通字符
      │                  │                                  │
      │         \endgroup 恢复正常 catcode                  ▼
      │         \scantokens 重新分词并执行          \tkz@codesplitt（红色 mdframed 框）
      │                  │                                  │
      ▼                  ▼                                  ▼
 VerbatimOut 写盘   \setbox\tkzexamplebox=\hbox{...}
 （fancyvrb）              │
      │           量宽度 → 与 \tkzexamplewidth(默认6cm) 比较
      │                  │
      │        ┌─────────┴─────────┐
      │     放得下：并排        放不下：上下堆叠
      │        │                     │
      ▼        ▼                     ▼
 \input{文件}执行          \tkz@result（图）  +  \tkz@code（码）
                          （外面套 \colorbox 或 \fcolorbox）
```

三句话总结：

1. **捕获**：`\find@…` 用“字符级定界符”把环境体原封不动地抓下来（L48–L65）。
2. **显示**：把特殊字符全设为 `catcode 12`（普通字符），于是 `\draw` 只是五个字，不会被执行（L169–170、L225–226）。
3. **执行**：去掉注释、存成字符串、恢复 `catcode`、`\scantokens` 重扫一遍，于是“字”又变回“命令”（L411–418）。

---

## 三、逐行精讲

### 3.1 版权与许可（L1–L22）

```latex
% Documentation of tkz-euclide
% Copyright 2022  Alain Matthes
% This work may be distributed and/or modified under the
% conditions of the LaTeX Project Public License, either version 1.3
% of this license or (at your option) any later version.
% The latest version of this license is in
%   http://www.latex-project.org/lppl.txt
% and version 1.3 or later is part of all distributions of LaTeX
% version 2005/12/01 or later.
%
% This work has the LPPL maintenance status "maintained".
%
% The Current Maintainer of this work is Alain Matthes.
```

- **L1** 文件用途一句话说明（这是 tkz-euclide 的文档配套文件，不是 tkz-euclide 本体）。
- **L2** 版权年份与作者。注意写的是 2022，而下面 L25 的版本日期是 2026/07/14——版权年份未随版本更新，属正常遗留。
- **L3–L5** LPPL（LaTeX Project Public License）授权声明：允许分发和修改，但必须遵守该许可证条款。
  - **L3** 授权起始句（`This work may be distributed and/or modified under the`）。
  - **L4** 指明许可证为 LPPL，版本 1.3 或“任何更新的版本”（`either version 1.3 ... or (at your option) any later version`）。
  - **L5** 联系上下文，与 L4 合为一句完整表述。
- **L6–L7** 指向许可证全文地址（`http://www.latex-project.org/lppl.txt`）。
- **L8–L9** LPPL 1.3 及以后版本已是所有 LaTeX 发行版的一部分（自 2005/12/01 起）。
- **L10** 只有一个 `%`：空注释行，作为视觉分隔。
- **L11** 维护状态声明：`maintained`（有人在维护，因此修改后若改名需遵守 LPPL 的改名义务）。
- **L12** 当前维护者：Alain Matthes。
- **L13** 空行。
- **L14–L20** 交代“环境 `codeexample` 原始代码的作者是 Till Tantau，来自 PGF 手册的 `pgfmanual-en-macros.tex`”，逐行是：
  - **L14** 注释起始 `%`（空注释，起分隔作用）。
  - **L15** 说明“原始代码的作者”（`The author of the original code`）。
  - **L16** 说明“环境 `'codeexample'` 的作者”（承接 L15，指明是哪个环境的代码）。
  - **L17** 指明来源文件 `pgfmanual-en-macros.tex`。
  - **L18** 版权归属 `(Copyright 2006 by Till Tantau)`。
  - **L19** 许可证位置 `See the file doc/generic/pgf/licenses/LICENSE for more details`。
  - **L20** 注释结束行（承接 L19）。
  这段是**出处声明**，也是理解后面代码风格的钥匙：整体写法（`\find@…` 捕获、`\@tempswa` 行号状态机、`\llap` 悬挂行号）全部来自 PGF 手册的示例环境。版权 2006 Till Tantau，许可证见 PGF 的 LICENSE。
- **L21** `H I G H L Y   E X P E R I M E N T A L`——作者自评“高度实验性”，提醒你：这里有大量“能用但脆弱”的 TeX 技巧，改动需谨慎。
- **L22** 中文注释：2026 年修改了原版的颜色设置，仅供 tkz-euclide 文档制作使用。对应下文 L31–L37 的 `\colorlet` 与 L279 新增的 `textcodecolors`。
- **L23** 分隔注释 `%<----...---->`，作者用它划分代码块（全文反复出现，功能相当于章节标题）。

### 3.2 宏包声明与选项（L24–L29）

```latex
\NeedsTeXFormat{LaTeX2e}
\ProvidesPackage{tkzexample-euclide}[2026/07/14 v1.45c (code and graphic)]
\RequirePackage{calc,mdframed,fancyvrb}
\newif\iftkzcodesaved
\DeclareOption{saved}{\tkzcodesavedtrue}
\ProcessOptions\relax
```

- **L24** `\NeedsTeXFormat{LaTeX2e}`：声明本文件需要 LaTeX2e 格式；若用 plain TeX 加载会立刻报错中止。
- **L25** `\ProvidesPackage{包名}[日期 版本 说明]`：声明包名 `tkzexample-euclide`、版本 `v1.45c`、日期 `2026/07/14`、用途 `(code and graphic)`。副作用是打上“已加载”标记，`\usepackage` 两次也只加载一次。这也是版本核对点：改动本文件后应同步改这里的日期/版本。
- **L26** `\RequirePackage{calc,mdframed,fancyvrb}`：三个必需依赖——
  - `calc`：支持 `\linewidth-1.5em-\tkz@hsep-\tkzexamplewidth` 这类“带运算符的宽度算式”（L364、L428 用到）；
  - `mdframed`：提供带 `linewidth / leftmargin / backgroundcolor / innermargin` 的框架（L215–L220、L272–L277）；
  - `fancyvrb`：提供 `VerbatimOut`（把环境体边读边写进文件，L348、L553）与 `\VerbatimEnvironment`（L347）。
- **L27** `\newif\iftkzcodesaved`：定义布尔开关三件套 `\iftkzcodesaved` / `\tkzcodesavedtrue` / `\tkzcodesavedfalse`。`\newif` 默认置**假**，所以不加选项时走“现场捕获”分支。
- **L28** `\DeclareOption{saved}{\tkzcodesavedtrue}`：声明包选项 `saved`；`\usepackage[saved]{tkzexample-euclide}` 时执行它，于是走“写文件再 `\input`”分支（L332 起）。
- **L29** `\ProcessOptions\relax`：真正处理选项（LaTeX 会按声明顺序执行对应代码）。`\relax` 只是吸收可能残留的空格/记号，标准写法。
- **L30** 分隔注释。

### 3.3 配色定义（L31–L37）

```latex
\colorlet{graphicbackground}{white} %图形背景色
\colorlet{codebackground}{white}%	代码背景色
\colorlet{codeonlybackground}{white}% 仅代码时背景色
\colorlet{numbackground}{white}%
\colorlet{textcodecolor}{green!50!black}% 代码文字颜色 新增
\colorlet{textcodecolors}{red!70!black}% 代码文字颜色 新增
\colorlet{numcolor}{gray}%
```

`\colorlet{新名}{颜色表达式}` 是 `xcolor` 的命令：定义一个新颜色名，值可以是 `white`、`green!50!black`（绿与黑各半）这类混合式。**这 7 行就是全宏包唯一的“配色总开关”**，改这里即可全局换肤，不必碰下面的逻辑。

- **L31** `graphicbackground` = 白：图形区的**底色**（`\tkz@frameltxset{graphicbackground}{...}` 的背景参数，L371、L379、L434）。
- **L32** `codebackground` = 白：代码区的**底色**（`\tkz@frameset{codebackground}{...}`，L369、L381、L432）。
- **L33** `codeonlybackground` = 白：`mdframed` 代码框的**背景色**（L218、L275、L459 的 `code` 键也改它）。
- **L34** `numbackground` = 白：行号数字小方块的底色（L183、L193、L239、L249…）。
- **L35** `textcodecolor` = `green!50!black`：`tkzexample` 代码文字颜色（墨绿）。行尾中文注释写“新增”，实际是原作者配色，注释可能是改写时误留。
- **L36** `textcodecolors` = `red!70!black`：**2026 年新增**的第二种代码文字色，只给 `tkzltxexample` 用（见 L279、L525），实测呈酒红。
- **L37** `numcolor` = `gray`：行号数字颜色。
- **L38** 分隔注释。

> 实用提示：想让代码区有底色，把 L32/L33 的 `white` 换成如 `blue!5`、`gray!8` 即可；想让代码框有边框，另需用 `frame code=<边框色>` 键（L127），因为默认 `\tkz@frameset` 是 `\colorbox`（无边框）。

### 3.4 代码字体、计数器、e-TeX 检查（L39–L46）

```latex
\def\code@style{\small\ttfamily}
\makeatletter
\newcounter{code@cnt}%
```

- **L39** `\def\code@style{\small\ttfamily}`：定义**代码文字的默认字体**：`\small` 小一号 + `\ttfamily` 等宽。后面 L172、L228、L285 都以 `\code@style\code@size` 的形式调用它；`code style=<...>` 键（L116）可整体替换。
  - ⚠ 概念澄清：这一行写在 `\makeatletter`（L40）**之前**，看起来像“@ 还是 other 字符时会定义错宏”，但实测无问题——因为 **`.sty`/`.cls` 文件被 LaTeX 读取时 `@` 本来就是字母（catcode 11）**（实测 `ATCATCODE=11`）。所以带 `@` 的内部宏名在包里可以直接写，L40 的 `\makeatletter` 只是保险写法。
- **L40** `\makeatletter`：把 `@` 的类别码设为 11（字母），使 `\tkz@code`、`\code@cnt` 这类“内部命名”能被当成一个完整控制序列。本文件后续所有 `\xxx@yyy` 都依赖它（虽然 .sty 里本已如此，写了更明确）。
- **L41** `\newcounter{code@cnt}`：创建**行号计数器**。配套操作：`\value{code@cnt}`（读值）、`\stepcounter`（加 1）、`\setcounter`（归 1，L112 的 `num` 键）。注意：它是全局计数器且**不会在每个示例结束时自动归零**，只有 `num` 键会显式 `\setcounter{..}{1}`，`global num` 则不归零（L115）。
- **L42** 空行（分隔下面的 e-TeX 检查）。

```latex
\ifx\scantokens\@undefined
  \PackageError{tkzexample-euclide}{You need to use extended latex
    (elatex) or (pdfelatex) to use this package}{}
\fi
```

- **L43** `\ifx\scantokens\@undefined`：判断 `\scantokens` 是否未定义。它是 e-TeX 扩展原语（`elatex`/`pdflatex`/`xelatex`/`lualatex` 都有，纯 `latex` 没有）。
- **L44–L45** 若未定义则抛 `\PackageError`，提示“必须用扩展 LaTeX 引擎”。原因见 L416：执行代码时要用 `\scantokens` 把字符串重新变成命令，没有它整个机制失效。
- **L46** `\fi` 结束条件。
- **L47** 空行。
- **L48 起** 进入最硬核的一段。

### 3.5 两个 verbatim 捕获宏（L48–L65）

```latex
% Define \find@tkzexample such that it doesn't destroy catcodes:
\begingroup
\catcode`|=0
\catcode`[= 1
\catcode`]=2
\catcode`\{=12
\catcode `\}=12
\catcode`\\=12 |gdef|find@tkzexample#1\end{tkzexample}[|endoftkzexample[#1]]
|endgroup
```

目的：定义一个宏 `\find@tkzexample`，把 `\begin{tkzexample}` 到 `\end{tkzexample}` 之间的**全部源码原封不动**抓成参数 `#1`，包括注释、换行、缩进、反斜杠。

- **L48** 注释：表明这段的目的是“定义 `\find@tkzexample` 时不破坏类别码（catcodes）”。
- **L49** `\begingroup`：开一个组，使下面所有 `\catcode` 改动**局部化**，出组自动还原（关键：不能污染整个文档）。
- **L50** ``\catcode`|=0``：把竖线 `|` 的类别码设为 0，即**让它当转义符**（代替反斜杠）。这是为了下面能把真正的 `\` 降级成普通字符。
- **L51** ``\catcode`[= 1``：`[` 设为 1（开组符），顶替 `{`。
- **L52** ``\catcode`]=2``：`]` 设为 2（闭组符），顶替 `}`。
- **L53** ``\catcode`\{=12``：`{` 降为普通字符（catcode 12）。
- **L54** ``\catcode `\}=12``：`}` 同样降为普通字符（写法上多一个空格，不影响结果）。
- **L55** ``\catcode`\\=12 |gdef|find@tkzexample#1\end{tkzexample}[|endoftkzexample[#1]]``：
  1. ``\catcode`\\=12`` 把反斜杠也降为普通字符；
  2. `|gdef` = `\gdef`（因为 `|` 现在是转义符）；
  3. `|find@tkzexample` = `\find@tkzexample`（新宏名）；
  4. 参数文本 `#1\end{tkzexample}`：这里的 `\end{tkzexample}` 已是**普通字符序列**（`\`、`{`、`}` 都是 catcode 12），所以 TeX 把“字面这 16 个字符”当作**定界符**去匹配，而不是当作 `\end` 宏调用；
  5. `[` = `{`、`]` = `}`，于是替换文本是 `\endoftkzexample{#1}`。

  最终效果：`\def\find@tkzexample#1\end{tkzexample}{\endoftkzexample{#1}}`——抓取到字面 `\end{tkzexample}` 之前的全部内容，交给 `\endoftkzexample` 处理。
- **L56** `|endgroup` = `\endgroup`：出组，把 `| [ ] { } \` 的类别码**全部还原**。由于是 `\gdef`，宏定义本身保留（全局）。
- **L57** 空行。

```latex
\begingroup
\catcode`|=0
\catcode`[= 1
\catcode`]=2
\catcode`\{=12
\catcode `\}=12
\catcode`\\=12 |gdef|find@tkzltxexample#1\end{tkzltxexample}[|endoftkzltxexample[#1]]
|endgroup
```

- **L58–L65** 与 L48–L56 **逐行同构**，只是环境名换成 `tkzltxexample`：
  - **L58** `\begingroup`（同 L49）
  - **L59** ``\catcode`|=0``（`|` 当转义符，同 L50）
  - **L60** ``\catcode`[= 1``（`[` 当左括号，同 L51）
  - **L61** ``\catcode`]=2``（`]` 当右括号，同 L52）
  - **L62** ``\catcode`\{=12``（`{` 降为普通字符，同 L53）
  - **L63** ``\catcode `\}=12``（`}` 降为普通字符，同 L54）
  - **L64** ``\catcode`\\=12 |gdef|find@tkzltxexample#1\end{tkzltxexample}[|endoftkzltxexample[#1]]``：反斜杠降级后，用 `|` 当转义符定义 `\find@tkzltxexample`，抓取到字面 `\end{tkzltxexample}` 之前的内容交给 `\endoftkzltxexample`（同 L55 的原理）
  - **L65** `|endgroup`（出组、恢复类别码，同 L56）
- **L66** 空行。

> 为什么非要用这种“字符级定界符”，不能用普通 `\newenvironment`？
> 因为普通环境在扫参数时，`%` 会按注释规则被吃掉、`\` 会被当成命令、空格和换行会被折叠——拿到的是“分词后的结果”，不是原文。这里的做法配合 L401–L406 把 `%`、`^^M` 设为 active，才能拿到**带原始类别码的 token 串**，从而既能原样排版、又能稍后重新执行。

### 3.6 `\returntospace`（L67–L76）

```latex
% define \returntospace.
%
% It should define NEWLINE as {}, spaces and tabs as \space.
\begingroup
\catcode`\^=7
\catcode`\^^M=13
\catcode`\^^I=13
\catcode`\ =13%
\gdef\returntospace{\catcode`\ =13\def {\space}\catcode`\^^I=13\def^^I{\space}\catcode`\^^M=13\def^^M{}}%
\endgroup
```

- **L67–L69** 注释：说明 `\returntospace` 的作用——把换行定义为“空”、把空格与制表符定义为 `\space`（即“恢复‘空格就是空格’的排版规则”）。
  - **L67** `% define \returntospace.`（标题行）
  - **L68** `%`：空注释行，起分隔作用
  - **L69** `% It should define NEWLINE as {}, spaces and tabs as \space.`：交代三条映射规则（换行 → 空、空格/制表符 → `\space`）
- **L70** `\begingroup`：局部化，避免下面把空格/换行设成 active 影响全文。
- **L71** ``\catcode`\^=7``：确保 `^` 是上标符（catcode 7），这样才能用 `^^M`、`^^I` 这种“上标记法”表示字符 13、9。
- **L72** ``\catcode`\^^M=13``：字符 13（回车/换行）设为 active，后面可定义它。
- **L73** ``\catcode`\^^I=13``：字符 9（制表符）设为 active。
- **L74** ``\catcode`\ =13``：空格设为 active（active 的空格才能被 `\def` 重新定义）。
- **L75** `\gdef\returntospace{...}`（全局定义，出组仍有效），内容是“现场重建这三个类别码”：
  - ``\catcode`\ =13\def {\space}``：空格 active，且定义为 `\space`（保留可见空格）；
  - ``\catcode`\^^I=13\def^^I{\space}``：制表符 active，等于一个空格；
  - ``\catcode`\^^M=13\def^^M{}``：换行 active，等于空（不产生段落）。
- **L76** `\endgroup`：还原 L70–L74 的类别码改动（`\gdef` 的宏保留）。
- **L77** 空行。

> 说明：`\returntospace` 是**从 PGF 手册抄来但本文件从未调用**的遗留代码（全文搜索仅此一处）。保留它不影响编译，删掉也安全。它的用途原本是“在 verbatim 排版结束后恢复空格/换行的常规行为”。

### 3.7 注释的四种处理方式（L78–L88）

```latex
\begingroup
\catcode`\%=13
\catcode`\^^M=13
\gdef\commenthandler{\catcode`\%=13\def%{\@gobble@till@return}}
\gdef\@gobble@till@return#1^^M{}
\gdef\@gobble@till@return@ignore#1^^M{\ignorespaces}
\gdef\typesetcomment{\catcode`\%=13\def%{\@typeset@till@return}}
\gdef\@typeset@till@return#1^^M{{\def%{\char`\%}\textsl{\color{red!60!green}\char`\%#1}}\par}
\gdef\typesetcommentnum{\catcode`\%=13\def%{\@typeset@till@return@num}}
\gdef\@typeset@till@return@num#1^^M{{\def%{\char`\%}\textsl{\char`\%#1}} \@@par}
\endgroup
```

这一段解决“**源码里的 `%` 注释该怎么办**”，给出两种互斥的策略，靠“重新定义 active 的 `%`”来切换：

- **L78** `\begingroup`：局部化 L79–L80 的类别码设置。
- **L79** ``\catcode`\%=13``：`%` 设为 active，使它可以被 `\def` 成宏（而不是 LaTeX 默认的 catcode 14“注释符”）。
- **L80** ``\catcode`\^^M=13``：换行设为 active（因为下面的 `\@gobble...` 要用 active 换行作为定界符）。
- **L81** `\commenthandler`（策略一：**吞掉注释**）：定义为“把 `%` 重新设成 active 宏，该宏调用 `\@gobble@till@return`”。执行代码前调用它（L412），注释就被丢弃。
- **L82** `\@gobble@till@return#1^^M{}`：吞掉从 `%` 到 active 换行之间的所有内容 `#1`，替换为空。这就是“注释真的消失”。
- **L83** `\@gobble@till@return@ignore#1^^M{\ignorespaces}`：同上，但吞完还加 `\ignorespaces`——把注释行留下的空格/空行一并吃掉（`ignorespaces` 键用，L478–L479）。
- **L84** `\typesetcomment`（策略二：**把注释排出来**）：把 `%` 定义成调用 `\@typeset@till@return`。显示代码时调用它（L198、L254、L311），这样 `% 这是一行注释` 会真的印在代码框里。
- **L85** `\@typeset@till@return#1^^M{...}`：排版注释本体：
  - ``\{\def%{\char`\%}...\}`` 局部把 `%` 定义成“画出百分号字符”，防止注释内容里再出现 `%` 时出错；
  - ``\textsl{\color{red!60!green}\char`\%#1}``：斜体 + 红绿混合色打印 `%` 与该行注释文字；
  - 末尾 `\par`：注释单独成行。
- **L86** `\typesetcommentnum`（策略二的行号版本）：把 `%` 定义成调用 `\@typeset@till@return@num`。L177、L290 在“显示行号”时改用它。
- **L87** `\@typeset@till@return@num#1^^M{...}`：与 L85 相同，但**不上色**（只斜体），末尾用 `\@@par` 断行。之所以区别对待，是因为带行号时注释必须与“行号状态机”配合，不能随便插入彩色盒子。
- **L88** `\endgroup`：还原 `%`、`^^M` 的类别码（`\gdef` 的 5 个宏保留）。
- **L89** 空行。

> 这里最关键的一点：环境体在捕获时（L405）已被 token 化成 active 的 `%`。**同一个 active `%` 记号，在“执行前”被 `\commenthandler` 改成“吞掉”，在“排版前”被 `\typesetcomment` 改成“印出来”**。所以同一段源码，可以一次执行一次显示，两不干扰。这是全包最精巧的设计。

### 3.8 盒子、长度、开关（L90–L101）

```latex
\let\tkz@frameset\colorbox
\let\tkz@frameltxset\colorbox
\newwrite\fileexample
\newdimen\tkzexamplewidth
\newdimen\tkz@hsep
	\tkz@hsep=0pt
\newif\ifcode@execute
\newif\ifcode@saved\code@savedfalse
\newif\ifnum@show \num@showfalse
\newif\ifcode@overhang
\newbox\tkzexamplebox
\newif\ifcode@vbox \code@vboxfalse
```

- **L90** `\let\tkz@frameset\colorbox`：给“代码框”的绘制方式起别名，默认等于 `\colorbox`（只铺底色、不画边框）。用法是 `\tkz@frameset{底色}{内容}`（两参数）。L127 的 `frame code=<颜色>` 键会把它换成 `\fcolorbox{边框色}`，从而变成 `\fcolorbox{边框色}{底色}{内容}`（三参数）。**这是一个“参数个数会随配置变化”的技巧**。
- **L91** `\let\tkz@frameltxset\colorbox`：同上，给“图形框”的绘制方式起别名；`frame tex=<颜色>` 键（L128）可把它变成带边框版本。
- **L92** `\newwrite\fileexample`：申请一个文件写入流 `\fileexample`。**全文件再未使用**（L562 之前搜索仅此一处）——是从别处抄来的遗留代码，可删。
- **L93** `\newdimen\tkzexamplewidth`：声明长度寄存器，含义是“**图形（结果）这一栏的宽度预算**”，默认值由 `every tkzexample` 设为 6cm（L143）。注意它不是“图形实测宽度”，而是“给图形留多宽”。
- **L94** `\newdimen\tkz@hsep`：声明长度，代码栏与图形栏之间的**水平间距**。
- **L95** `\tkz@hsep=0pt`：初值 0（行首那个制表符是排版噪声，无害）。`hsep=<长度>` 键可改（L131）。
- **L96** `\newif\ifcode@execute`：开关“是否执行代码生成图”。默认假，但 `\tkzexample` 开头会 `\code@executetrue`（L334、L388），所以默认是“执行”。
- **L97** `\newif\ifcode@saved\code@savedfalse`：开关“代码参数是**文件名**还是**代码原文**”。若为真，`\tkz@code` 就 `\input{#1}` 而不是排 `#1`（L209）。`saved` 分支在 L367 置真。
- **L98** `\newif\ifnum@show \num@showfalse`：开关“是否显示行号”。默认假。
- **L99** `\newif\ifcode@overhang`：开关“**布局方向**”。默认假 = 图在左、码在右；为真 = 码在左、图在右（实测见“实测验证记录”D）。**注意这个开关在默认分支里从未被置真**——只有键能置真。
- **L100** `\newbox\tkzexamplebox`：声明盒子寄存器，用于**承装执行出来的图形**。要点：`\box\tkzexamplebox` 是“取用”，取用后盒子变空（所以只能排一次，见 L158）。
- **L101** `\newif\ifcode@vbox \code@vboxfalse`：开关“是否用 `\vbox` 排版执行结果”。`vbox` 键（L137–L142、L484）会置真并改 `\hsize`。
- **L102** 单个 `%` 作分隔。

### 3.9 `tkzexample` 的键值表（L103–L144）

```latex
\pgfqkeys{/tkzexample}{%
  execute code/.is if        = code@execute,
  show num/.is if            = num@show,
  overhang/.is if            = code@overhang,
  code only/.code            = {\code@executefalse},
  width/.code                = {\setlength\tkzexamplewidth{#1}},
  ...
  every tkzexample/.style={width=6cm},
}%
```

`\pgfqkeys{/tkzexample}{...}` 在 `/tkzexample` 路径下**批量定义键**。以后 `\begin{tkzexample}[width=6cm,small]` 里的每个键就在这里被查表执行。

- **L103** `\pgfqkeys{/tkzexample}{%`：开始定义键族（`pgfkeys` 是 pgf 的键值系统，tikz 自带）。
- **L104** `execute code/.is if = code@execute`：`.is if` 把键做成**布尔开关**，直接绑定 `\ifcode@execute`。可写 `execute code=true/false`。
- **L105** `show num/.is if = num@show`：同上，绑定 `\ifnum@show`。`show num` 只开编号、**不重置计数器**（编号接着上一段往下走）。
- **L106** `overhang/.is if = code@overhang`：本想做成布尔键——但**被 L111 的同名键覆盖**（pgfkeys 后定义的处理器取代先前的），实际失效。所以只能写 `overhang`（不带值）；写 `overhang=false` 会报“键不接受值”类错误。这是文件里一个真实的小 bug（无害，若想修，加 `overhang/.default=true` 或删除 L106）。
- **L107** `code only/.code = {\code@executefalse}`：`code only` 键 = “只排代码、不执行”。这也是本工程用得最多的键（`[code only,small]`）。
- **L108** `width/.code = {\setlength\tkzexamplewidth{#1}}`：设置**图形栏的宽度预算**（不是代码栏宽度）。`width=5.5cm` 表示“给图留 5.5cm，超过就改为上下排”。
- **L109** `code/.code = {\colorlet{codebackground}{#1}}`：临时改代码区底色（如 `code=red!20`）。
- **L110** `graphic/.code = {\colorlet{graphicbackground}{#1}}`：临时改图形区底色（如 `graphic=blue!20`）。
- **L111** `overhang/.code = {\code@overhangtrue}`：实际的 `overhang` 处理器——**只置真，不能置假**，且覆盖了 L106。
- **L112** `num/.code = {\num@showtrue\setcounter{code@cnt}{1}}`：开编号**并从 1 重新开始**（`\setcounter{..}{1}`）。所以第一个示例用 `num`，后续用 `global num` 可延续编号。
- **L113** `numcolor/.code = {\colorlet{numcolor}{#1}}`：改行号数字颜色。
- **L114** `numbkgcolor/.code = {\colorlet{numbackground}{#1}}`：改行号小方块的底色。
- **L115** `global num/.code = {\num@showtrue}`：只开编号、**不重置**计数器。
- **L116** `code style/.code = {\def\code@style{#1}}`：整体替换代码字体，如 `code style=\ttfamily\footnotesize`。
- **L117** `normal/.code = {\def\code@size{\normalsize}}`：代码用正常字号。
- **L118** `small/.code = {\def\code@size{\small}}`：代码用小字号（工程里最常用）。
- **L119** `very  small/.code = {\def\code@size{\footnotesize}}`：`very small` 键用脚注字号。注意键名中间**两个空格**——pgfkeys 会裁掉首尾空格但不裁中间，所以键名实际是 `very  small`（两个空格），写成 `very small`（一个空格）**可能匹配不上**。这是原包遗留的坑。
- **L120** `right margin/.code = {\def\tkz@rightmargin{#1}}`：mdframed 的右外边距。
- **L121** `left margin/.code = {\def\tkz@leftmargin{#1}}`：mdframed 的左外边距。
- **L122** `inner left margin/.code`：框**内**左留白。
- **L123** `inner right margin/.code`：框内右留白。
- **L124** `inner top margin/.code`：框内上留白。
- **L125** `inner bottom margin/.code`：框内下留白。
- **L126** `line frame width/.code = {\def\tkz@linewidth{#1}}`：代码框线宽（`mdframed` 的 `linewidth`）。注释写“框线粗细，即线宽”。**注意 `\tkz@linewidth` 不是用 `\newdimen` 声明的长度寄存器，而是普通宏**，只能靠“默认键先赋值”才有意义（L339、L392、L503 都先设 `line frame width`）。
- **L127** `frame code/.code = {\def\tkz@frameset{\fcolorbox{#1}}}`：给代码框加**边框**。原理：原来 `\tkz@frameset` = `\colorbox`（吃 2 个参数），换成 `\fcolorbox{#1}` 后还剩 2 个参数要吃，于是调用点 `\tkz@frameset{底色}{内容}` 自动变成 `\fcolorbox{边框色}{底色}{内容}`。**参数个数没变，语义变了**——非常简洁的柯里化技巧。
- **L128** `frame tex/.code = {\def\tkz@frameltxset{\fcolorbox{#1}}}`：同样给**图形框**加边框。
- **L129** `above skip/.code = {\def\tkz@above{#1}}`：示例**上方**的间距代码（如 `\smallskip`）。注意 L400 里 `%\tkz@above` 被注释掉了，所以这个键目前**实际不生效**。
- **L130** `below skip/.code = {\def\tkz@below{#1}}`：示例**下方**的间距代码，L383、L451 会执行，生效。
- **L131** `hsep/.code = {\setlength\tkz@hsep{#1}}`：设置代码栏与图形栏的水平间距（如 `2pt`）。
- **L132** `pre/.code = {\def\code@pre{#1}}`：执行代码**前**插入的内容（宏层面的钩子）。
- **L133** `post/.code = {\def\code@post{#1}}`：执行代码**后**插入的内容。
- **L134–L136** `latex/.code`（一条键，占 3 行）：
  ```latex
  latex/.code = {\setlength\tkzexamplewidth{#1}%
                 \def\code@preadd{\begin{minipage}{#1}}%
                 \def\code@postadd{\end{minipage}}},
  ```
  - **L134** `\setlength\tkzexamplewidth{#1}`：设宽度预算为 `#1`（同时决定了“放得下/放不下”的判定阈值）。
  - **L135** `\def\code@preadd{\begin{minipage}{#1}}`：给执行内容加上**左包装**——开一个宽度恰为 `#1` 的 minipage，于是图形被**限制**在 `#1` 宽之内。
  - **L136** `\def\code@postadd{\end{minipage}}`：对应的**右包装**（闭合 minipage）。
  作用：`latex=6cm` 实际是“图宽 6cm，且强制裁到 6cm”。这是工程里最常用的键（`[latex=6cm,small]`）。
- **L137–L142** `vbox/.code`（一条键，占 6 行）：
  ```latex
  vbox/.code = {\code@vboxtrue
                \def\code@preadd{\noindent
                \vbox\bgroup
                \setlength{\hsize}{\linewidth-6pt}%
                }%
                \def\code@postadd{\egroup}},
  ```
  - **L137** `\code@vboxtrue`：打开 `\ifcode@vbox` 开关（见 L101）。
  - **L138** `\def\code@preadd{\noindent`：左包装开始，取消段首缩进。
  - **L139** `\vbox\bgroup`：开一个竖直盒（`\bgroup` 而非 `{`，以便与 `\egroup` 配对跨行）。
  - **L140** `\setlength{\hsize}{\linewidth-6pt}%`：把盒内行宽设为整行宽 − 6pt（左右各留 3pt 余量）。
  - **L141** `}%`：结束 `\code@preadd` 的定义。
  - **L142** `\def\code@postadd{\egroup}},`：右包装 = 关闭竖直盒；末尾逗号是键表的分隔符。
  用于“图要按整段宽度断行”的场合。
- **L143** `every tkzexample/.style={width=6cm}`：定义样式 `every tkzexample`，默认给每个示例 `width=6cm`。L344、L397 会以 `every tkzexample,#1` 的形式先应用它、再应用用户给的键——所以**用户的键会覆盖这里的默认值**。
- **L144** `}%`：结束键表。

### 3.10 默认空宏（L145–L151）

```latex
\def\code@size{}%
\def\code@pre{}%
\def\code@post{}%
\def\code@preadd{}%
\def\code@postadd{}%
\def\tkz@above{\par}%
\def\tkz@below{\par}%
```

- **L145** `\def\code@size{}`：代码字号默认“继承外层”，即不额外调字号。被 `normal/small/very small` 键覆盖。
- **L146** `\def\code@pre{}`：执行前钩子默认为空。
- **L147** `\def\code@post{}`：执行后钩子默认为空。
- **L148** `\def\code@preadd{}`：执行内容的**外层左包装**（`latex` 键放 `\begin{minipage}`，`vbox` 键放 `\vbox\bgroup`）。
- **L149** `\def\code@postadd{}`：对应的右包装（`\end{minipage}`、`\egroup`）。这一对必须在同一层，否则 `\bgroup/\egroup` 不配对。
- **L150** `\def\tkz@above{\par}`：示例上方的默认间隔 = 一个段落断行。可被 `above skip` 覆盖（但如 L129 所述，调用点被注释了）。
- **L151** `\def\tkz@below{\par}`：示例下方的默认间隔 = 段落断行。可被 `below skip` 覆盖并真的生效（L383、L451）。
- **L152** 空行。
- **L153** 注释 `% execution du code`（法文：“执行代码”）——提示下面开始是“真正跑代码”的部分。

### 3.11 `\tkz@result`：排版执行结果（L154–L161）

```latex
\def\tkz@result{%
 \begin{minipage}[t]{\wd\tkzexamplebox}%
   \hrule width0pt
   \code@size
   \box\tkzexamplebox
   \leavevmode
 \end{minipage}%
}%
```

作用：把承装在 `\tkzexamplebox` 里的图形**按它的自然宽度**排出来，顶部对齐。

- **L154** `\def\tkz@result{%`：定义宏，无参数。
- **L155** `\begin{minipage}[t]{\wd\tkzexamplebox}%`：开一个**顶部对齐**的小页，宽度 = 盒子的实际宽度 `\wd\tkzexamplebox`。要点：`\wd` 必须在 `\box` 取用**之前**读，否则盒子已被清空（宽度变 0）。
- **L156** `\hrule width0pt`：插入一条**零宽水平线**。妙用：让 minipage 立刻进入“竖直模式”并给出一个基线参照点，避免第一行内容被 minipage 顶部“吸”上去导致与左侧代码**基线不齐**。这是 TeX 排版里经典的“基线对齐小技巧”。
- **L157** `\code@size`：应用当前代码字号（`normal/small/very small`）。图形里的文字大小会跟着代码字号走。
- **L158** `\box\tkzexamplebox`：把盒子内容**取用**排出（取用后 `\tkzexamplebox` 变空，所以此宏**只能调用一次**；若代码里写两次 `\tkz@result`，第二次是空的）。
- **L159** `\leavevmode`：从竖直模式“离开”，保证 minipage 正常收尾（否则零宽规则后面直接 `\end{minipage}` 可能产生 underfull 警告）。
- **L160** `\end{minipage}%`：关闭小页。`[t]` + 首行 `\hrule` 组合保证“图的顶部与代码框顶部大致齐平”。
- **L161** `}%`：宏定义结束。
- **L162** 空行。

### 3.12 `\tkz@code`：排版代码本体（L163–L212）

这是“把源码印出来”的核心（**不执行**）。参数 `#1` 有两种含义：普通分支里是**源码原文**，`saved` 分支里是**文件名**（靠 `\ifcode@saved` 区分，L209）。

```latex
\newcommand\tkz@code[1]{%
\begin{minipage}[t]{\code@width}{%
\color{textcodecolor}%
\parskip=\z@
\hrule width\z@
\vskip-.25em
```

- **L163** `\newcommand\tkz@code[1]{%`：定义单参数宏。用 `\newcommand` 是为了防止重复定义。
- **L164** `\begin{minipage}[t]{\code@width}{%`：开**顶部对齐**的定宽小页，宽度用 `\code@width`（由调用方算好：并排时是“剩余宽度”，堆叠时是整行宽，见 L357、L364、L421、L428）。紧跟一个 `{` 开组——**用组而不是 `\begingroup`**，是为了把下面所有 ``\catcode`、``\let` 改动局部化（L210 的 `}` 与它配对）。
- **L165** `\color{textcodecolor}%`：整段代码文字用墨绿（L35）。`tkzltxexample` 用另一个宏 `\tkz@codesplitt`，那里换成红色。
- **L166** `\parskip=\z@`：段间距设为 0，保证代码行**紧贴**，不出现“行与行之间多一条缝”。
- **L167** `\hrule width\z@`：同 L156 的零宽规则，“撑”出竖直模式、定基线。
- **L168** `\vskip-.25em`：把 L167 那条零宽规则带来的**额外垂直间隙**往回拉 0.25em，使首行代码不至于离框顶太远（微调对齐）。

```latex
\let\do\@makeother
\dospecials
\frenchspacing
\code@style\code@size
\obeylines
\@vobeyspaces
\@tempswafalse
```

- **L169** `\let\do\@makeother`：把临时宏 `\do` 指向 `\@makeother`（“把下一个字符的类别码改成 12”）。
- **L170** `\dospecials`：LaTeX 预置的“特殊字符清单”，展开为 `\do\{ \do\} \do\ \do\$ \do\& \do\# \do\^ \do\_ \do\% \do\~` 等。配合上一行，等于**把所有特殊字符一次性降为普通字符**。这就是“代码不被执行”的技术核心：`\draw` 里的反斜杠此时只是普通字符。
  - 关键区分：这里改变的是**当前类别码**，只影响之后从文件读入的内容（`\input`，L209 的 saved 情形）。普通分支的 `#1` 早在捕获时就已成 token，此处改类别码对已读 token 不起作用——那些 token 在 L401–L406 时已被定为“普通字符/active”，所以同样“死掉”。
- **L171** `\frenchspacing`：句号后不加额外空格（代码里常有 “.”，否则间距会不匀）。
- **L172** `\code@style\code@size`：应用代码字体（L39）与字号（L145/L117–L119）。
- **L173** `\obeylines`：把换行（`^^M`）设为 active 并令其等于 `\par`——于是**源码的每一行 = 一个段落**，行行对应。
- **L174** `\@vobeyspaces`：把空格设为 active 并保留——于是**缩进看得见**（多个空格不会被压成一个）。
- **L175** `\@tempswafalse`：初始化一个临时开关，供下面 `\par` 状态机使用（见 L178/L199 的解释）。

```latex
\ifnum@show
   \typesetcommentnum
   \def\par{%
         \if@tempswa
            \leavevmode\null\@@par\penalty\interlinepenalty
            \everypar{\setlength\fboxsep{1pt}%
                      \noindent\parskip=0pt%
                      \llap{\colorbox{numbackground}{\textcolor{numcolor}{%
                      \footnotesize\number\value{code@cnt}}}\enspace}%
                  \stepcounter{code@cnt}}%
         \else
           \@tempswatrue
           \ifhmode\@@par\penalty\interlinepenalty\fi%
         \fi
         }%
        \everypar{\setlength\fboxsep{1pt}%
                  \noindent\parskip=0pt%
                  \llap{\colorbox{numbackground}{\textcolor{numcolor}{%
                  \footnotesize\number\value{code@cnt}}}\enspace}%
                  \stepcounter{code@cnt}%
                 }%
\else
```

- **L176** `\ifnum@show`：分支入口——“是否显示行号”。
- **L177** `\typesetcommentnum`：把 active `%` 切成“排版注释但不加色”的版本（L86–L87）。为什么换：带行号时每行开头由 `\everypar` 插入行号盒子，若注释再染色插入盒子容易打架，所以用朴素版。
- **L178** `\def\par{%`：**重定义换行**（因为 L173 `\obeylines` 让每行末尾的 `^^M` 等同于 `\par`）。这个 `\par` 里藏着一个“两段式状态机”：
  - 若 `\if@tempswa` 为真（说明不是第一次换行）：`\leavevmode\null\@@par\penalty\interlinepenalty` ——先进入水平模式、放一个空盒 `\null`（让这一行“确实存在”），再真正断行，并加上行间惩罚值（避免断页过松）；随后**重设 `\everypar`**，使下一行继续带行号。
  - 否则（第一次）：`\@tempswatrue`（置真）并 `\ifhmode\@@par...\fi` 正常断行。
  - **目的**：让开头那一行不产生多余的空行号，而后续每一行都能被 `\everypar` 打上号。（每次 `\par` 都重设 `\everypar`，是因为 `\everypar` 在段落开始后会被 TeX 清空。）
- **L179–L196** 上述 `\par` 状态机与 `\everypar` 的**逐行细节**：

| 行 | 代码 | 作用 |
|---|---|---|
| L179 | `\if@tempswa` | 判断“是否已经换过一次行”（状态机开关） |
| L180 | `\leavevmode\null\@@par\penalty\interlinepenalty` | 后续换行：进入水平模式 → 放空盒 `\null`（保证这一行真实存在）→ 真断行 → 加行间惩罚值（防断页过松） |
| L181 | `\everypar{\setlength\fboxsep{1pt}%` | 重设 `\everypar`（段落开始后 TeX 会清空它，不重设下一行就没号）：行号方块内边距 1pt |
| L182 | `\noindent\parskip=0pt%` | 段首不缩进、段间距 0 |
| L183 | `\llap{\colorbox{numbackground}{\textcolor{numcolor}{%` | 开始零宽左悬挂：行号底色方块 + 行号字色 |
| L184 | `\footnotesize\number\value{code@cnt}}}\enspace}%` | 脚注字号 + 当前计数值 + 半角空隙，并闭合三层括号 |
| L185 | `\stepcounter{code@cnt}}%` | 计数器加 1（放在“印号”**之后**），结束 `\everypar` |
| L186 | `\else` | “第一次换行”的分支 |
| L187 | `\@tempswatrue` | 开关置真（下次再换行走“后续换行”分支） |
| L188 | `\ifhmode\@@par\penalty\interlinepenalty\fi%` | 若在水平模式就正常断行——首行**不**插入空盒，避免多出一个空行号 |
| L189 | `\fi` | 结束 `\if@tempswa` |
| L190 | `}%` | 结束 `\def\par{...}` |
| L191 | `\everypar{\setlength\fboxsep{1pt}%` | 单独为**第一段**设置 `\everypar`（`\par` 里的重设只对“后续行”生效） |
| L192 | `\noindent\parskip=0pt%` | 同 L182 |
| L193 | `\llap{\colorbox{numbackground}{\textcolor{numcolor}{%` | 同 L183 |
| L194 | `\footnotesize\number\value{code@cnt}}}\enspace}%` | 同 L184 |
| L195 | `\stepcounter{code@cnt}%` | 同 L185 |
| L196 | `}%` | 结束第一段的 `\everypar` |

- **L183–L185 要点**：
  - `\llap{...}`：把内容按**零宽度**排在当前位置**左侧**（left overlap）。效果：行号悬挂在代码行左边，**不占用**代码行的缩进空间（作者在 L297 的中文注释里也点明了这一点：等同 `\hbox to 0pt{\hss 内容}`）。
  - `\colorbox{numbackground}{\textcolor{numcolor}{\footnotesize\number\value{code@cnt}}}`：带底色的小方块 + 灰色脚注字号数字 + 当前计数值。
  - `\enspace`：行号与代码之间留半角空隙。
- **L185/L195 关键时序**：`\stepcounter` 在“印号”之后执行——所以**印出的号是加 1 之前的当前值**，`num` 键从 1 开始时第一行正好显示 1（实测 B：1、2、3）。
- **L197** `\else`：无行号分支开始。

```latex
   \typesetcomment
     \def\par{%
              \if@tempswa
                 \leavevmode\null\@@par\penalty\interlinepenalty%
              \else
                 \@tempswatrue
                 \ifhmode\@@par\penalty\interlinepenalty\fi%
              \fi
             }%
\fi
\obeylines
```

- **L198** `\typesetcomment`：把 active `%` 切成“斜体+红绿”的注释排版版（L84–L85）。这就是为什么代码框里能看到 `% 必要的说明`，而且看得见百分号。
- **L199–L206** 无行号版的 `\par` 状态机——与 L178–L190 **同一套逻辑**，只是**不再设置 `\everypar`**（不需要号），逐行为：

| 行 | 代码 | 作用 |
|---|---|---|
| L199 | `\def\par{%` | 重定义换行（`\obeylines` 使每行末尾 `^^M` = `\par`） |
| L200 | `\if@tempswa` | 判断是否已换过一次行 |
| L201 | `\leavevmode\null\@@par\penalty\interlinepenalty%` | 后续换行：水平模式 + 空盒 `\null` + 真断行 + 行间惩罚 |
| L202 | `\else` | 第一次换行 |
| L203 | `\@tempswatrue` | 开关置真 |
| L204 | `\ifhmode\@@par\penalty\interlinepenalty\fi%` | 正常断行，不插空盒 |
| L205 | `\fi` | 结束条件 |
| L206 | `}%` | 结束 `\def\par` |

  为什么仍保留 `\null`：让**空行真的表现为一个空行**（有一个真实的空行盒），而不是被 TeX 的“空段落丢弃”规则吞掉——这正是“代码行数与源码行数一一对应”的保证。
- **L207** `\fi`：结束“是否显示行号”分支。
- **L208** `\obeylines`：再设一次（与 L173 重复，但无害；作者可能是为了防止前面的 `\def\par` 影响它）。

```latex
\ifcode@saved\input{#1}\else#1\fi%
}% end of content for the minipage
\end{minipage}%
}%
```

- **L209** `\ifcode@saved\input{#1}\else#1\fi%`：**分水岭**——
  - `saved` 情形：`#1` 是文件名，`\input{...}` 读入时按 L169–L174 的类别码设置，于是文件内容**原样呈现**（这就是 saved 模式下代码依然能正确显示的原因）；
  - 普通情形：`#1` 是已捕获的 token 串，直接排出来。
- **L210** `}`：与 L164 的 `{` 配对，结束“类别码局部化”的组。
- **L211** `\end{minipage}%`：关闭小页。
- **L212** `}%`：宏定义结束。
- **L213** 空行。

### 3.13 `\tkz@codesplit`：mdframed 版代码框（L214–L268）

与 `\tkz@code` 的**唯一结构性差别**：外层不是 `\colorbox`，而是 `mdframed` 环境——因此可以设置**左右外边距、内边距、框线宽、背景色**。它用于“只排代码”的整宽展示（L447）。

```latex
\newcommand\tkz@codesplit[1]{%
\begin{mdframed}[linewidth        = \tkz@linewidth,
                 leftmargin       = \tkz@leftmargin,
                 rightmargin      = \tkz@rightmargin,
                 backgroundcolor  = codeonlybackground,
                 innerleftmargin  = \tkz@innerleftmargin,
                 innertopmargin   = \tkz@innertopmargin]
\begingroup
\color{textcodecolor}%
```

- **L214** `\newcommand\tkz@codesplit[1]{%`：定义单参数宏（`#1` = 源码或文件名）。
- **L215** `\begin{mdframed}[linewidth = \tkz@linewidth,`：开 mdframed 框，**框线宽**取自 L126 的 `line frame width` 键。
- **L216** `leftmargin = \tkz@leftmargin,`：**左外边距**（框与页面左边距的距离）取自 L121。
- **L217** `rightmargin = \tkz@rightmargin,`：右外边距，取自 L120。
- **L218** `backgroundcolor = codeonlybackground,`：背景色用 L33 的 `codeonlybackground`（“仅代码”专用底色）。`code` 键（L459）会改它。
- **L219** `innerleftmargin = \tkz@innerleftmargin,`：框内左留白（L122）。
- **L220** `innertopmargin = \tkz@innertopmargin]`：框内上留白（L124）。
- **L221** `\begingroup`：开组以局部化下面的类别码改动。**为什么这里用 `\begingroup/\endgroup` 而不是 `{ }`**：因为中间跨越了 `\begin{mdframed}...\end{mdframed}` 环境边界，花括号组不方便跨环境配对（mdframed 内部会做自己的分组处理），而 `\begingroup` 更稳。
- **L222** `\color{textcodecolor}%`：代码文字墨绿。

```latex
\parskip=\z@
\hrule width0pt
\let\do\@makeother
\dospecials
\frenchspacing
\code@style\code@size
\obeylines
\@vobeyspaces
\@tempswafalse
```

- **L223** `\parskip=\z@`：段间距 0（行贴行）。
- **L224** `\hrule width0pt`：零宽规则，定基线（同 L156/L167）。
- **L225** `\let\do\@makeother`：把 `\do` 指向“改类别码为 12”。
- **L226** `\dospecials`：所有特殊字符降为普通字符——**本框内的一切都不执行**（连 `\input` 进来的文件也按字面排）。
- **L227** `\frenchspacing`：匀化标点间距。
- **L228** `\code@style\code@size`：应用字体与字号。
- **L229** `\obeylines`：一行 = 一段。
- **L230** `\@vobeyspaces`：保留空格缩进。
- **L231** `\@tempswafalse`：初始化 `\par` 状态机开关。

```latex
\ifnum@show
\typesetcommentnum
\def\par{%
       \if@tempswa
           \leavevmode\null\@@par\penalty\interlinepenalty
           \everypar{\setlength\fboxsep{1pt}%
           \noindent\parskip=0pt%
                     \llap{\colorbox{numbackground}{\textcolor{numcolor}{%
                  \footnotesize\number\value{code@cnt}}}\enspace}%
                  \stepcounter{code@cnt}}%
       \else
           \@tempswatrue
           \ifhmode\@@par\penalty\interlinepenalty\fi
       \fi
}%
\everypar{\setlength\fboxsep{1pt}%
          \noindent\parskip=0pt%
          \llap{\colorbox{numbackground}{\textcolor{numcolor}{%
          \footnotesize\number\value{code@cnt}}}\enspace}%
          \stepcounter{code@cnt}%
          }%
\else
```

- **L232** `\ifnum@show`：是否显示行号。
- **L233** `\typesetcommentnum`：行号模式下的注释排版（无彩色）。
- **L234–L252** 行号模式的两段式 `\par` 状态机 + 第一段的 `\everypar`，与 L178–L196 **逐行同构**：

| 行 | 代码 | 对应行（解释见 3.12） |
|---|---|---|
| L234 | `\def\par{%` | L178 |
| L235 | `\if@tempswa` | L179 |
| L236 | `\leavevmode\null\@@par\penalty\interlinepenalty` | L180 |
| L237 | `\everypar{\setlength\fboxsep{1pt}%` | L181 |
| L238 | `\noindent\parskip=0pt%` | L182 |
| L239 | `\llap{\colorbox{numbackground}{\textcolor{numcolor}{%` | L183 |
| L240 | `\footnotesize\number\value{code@cnt}}}\enspace}%` | L184 |
| L241 | `\stepcounter{code@cnt}}%` | L185 |
| L242 | `\else` | L186 |
| L243 | `\@tempswatrue` | L187 |
| L244 | `\ifhmode\@@par\penalty\interlinepenalty\fi` | L188（行尾无 `%`，与 L188 的微小差别） |
| L245 | `\fi` | L189 |
| L246 | `}%` | L190 |
| L247 | `\everypar{\setlength\fboxsep{1pt}%` | L191（第一段专用） |
| L248 | `\noindent\parskip=0pt%` | L192 |
| L249 | `\llap{\colorbox{numbackground}{\textcolor{numcolor}{%` | L193 |
| L250 | `\footnotesize\number\value{code@cnt}}}\enspace}%` | L194 |
| L251 | `\stepcounter{code@cnt}%` | L195 |
| L252 | `}%` | L196 |

- **L237–L241 要点**：行号盒子 = `\setlength\fboxsep{1pt}`（方块内边距 1pt）→ `\noindent\parskip=0pt`（段首无缩进）→ `\llap{...}`（零宽左悬挂）→ `\colorbox{numbackground}{\textcolor{numcolor}{\footnotesize\number\value{code@cnt}}}`（底色 + 灰号）→ `\enspace` → `\stepcounter{code@cnt}`（加 1）。
- **L253** `\else`：切到“无行号”分支。

```latex
\typesetcomment%
\def\par{%
         \if@tempswa
             \leavevmode\null\@@par\penalty\interlinepenalty%
         \else
             \@tempswatrue
             \ifhmode\@@par\penalty\interlinepenalty\fi%
         \fi
}%
\fi
\obeylines
```

- **L254** `\typesetcomment`：注释按 L84–L85 的样式排出来（斜体 + 红绿）。
- **L255–L262** 无行号版 `\par` 状态机，与 L199–L206 逐行同构：L255 `\def\par{%`（=L199）、L256 `\if@tempswa`（=L200）、L257 `\leavevmode\null\@@par\penalty\interlinepenalty%`（=L201）、L258 `\else`（=L202）、L259 `\@tempswatrue`（=L203）、L260 `\ifhmode\@@par\penalty\interlinepenalty\fi%`（=L204）、L261 `\fi`（=L205）、L262 `}%`（=L206）。
- **L263** `\fi`：结束行号分支。
- **L264** `\obeylines`：重复设置（无害）。

```latex
\ifcode@saved\input{#1}\else #1\fi
\endgroup
\end{mdframed}%
}%
```

- **L265** `\ifcode@saved\input{#1}\else #1\fi`：saved 时读文件、否则排原文（同 L209）。
- **L266** `\endgroup`：与 L221 配对，还原类别码。
- **L267** `\end{mdframed}%`：关闭框架。
- **L268** `}%`：宏结束。
- **L269** 空行。

### 3.14 `\tkz@codesplitt`：红色代码框（新增，L270–L326）

```latex
%<----------------------------新增----------->
\newcommand\tkz@codesplitt[1]{%
```

- **L270** 注释 `新增`：标明这一段是 2026 年新增的。
- **L271** `\newcommand\tkz@codesplitt[1]{%`：定义新宏（名字末尾多一个 `t`，可理解为 “typeset/tex” 版），结构与 `\tkz@codesplit` **逐行对应**。

**与 `\tkz@codesplit` 的唯一实质区别在 L279：**

- **L272** `\begin{mdframed}[linewidth = \tkz@linewidth,` — 同 L215。
- **L273** `leftmargin = \tkz@leftmargin,` — 同 L216。
- **L274** `rightmargin = \tkz@rightmargin,` — 同 L217。
- **L275** `backgroundcolor = codeonlybackground,` — 同 L218。
- **L276** `innerleftmargin = \tkz@innerleftmargin,` — 同 L219。
- **L277** `innertopmargin = \tkz@innertopmargin]` — 同 L220。
- **L278** `\begingroup` — 同 L221。
- **L279** `\color{textcodecolors}%` — **换成 `textcodecolors`（酒红 `red!70!black`，L36）**。这就是“`tkzltxexample` 的代码为什么是红色”（实测 E 已确认）。
- **L280** `\parskip=\z@` — 同 L223。
- **L281** `\hrule width0pt` — 同 L224。
- **L282** `\let\do\@makeother` — 同 L225。
- **L283** `\dospecials` — 同 L226（一律不执行）。
- **L284** `\frenchspacing` — 同 L227。
- **L285** `\code@style\code@size` — 同 L228。
- **L286** `\obeylines` — 同 L229。
- **L287** `\@vobeyspaces` — 同 L230。
- **L288** `\@tempswafalse` — 同 L231。
- **L289** `\ifnum@show` — 同 L232。
- **L290** `\typesetcommentnum` — 同 L233。
- **L291–L319** 与 L234–L262 **完全平行**（唯一差别是 L279 的文字颜色），逐行对应如下：

| 行 | 代码 | 对应行（解释见 3.13） |
|---|---|---|
| L291 | `\def\par{%` | L234 |
| L292 | `\if@tempswa` | L235 |
| L293 | `\leavevmode\null\@@par\penalty\interlinepenalty` | L236 |
| L294 | `\everypar{\setlength\fboxsep{1pt}%` | L237 |
| L295 | `\noindent\parskip=0pt%` | L238 |
| L296 | `\llap{\colorbox{numbackground}{\textcolor{numcolor}{%` | L239 |
| L297 | `\footnotesize\number\value{code@cnt}}}\enspace}%`（行尾带作者中文注释） | L240 |
| L298 | `\stepcounter{code@cnt}}%` | L241 |
| L299 | `\else` | L242 |
| L300 | `\@tempswatrue` | L243 |
| L301 | `\ifhmode\@@par\penalty\interlinepenalty\fi` | L244 |
| L302 | `\fi` | L245 |
| L303 | `}%` | L246 |
| L304 | `\everypar{\setlength\fboxsep{1pt}%` | L247 |
| L305 | `\noindent\parskip=0pt%` | L248 |
| L306 | `\llap{\colorbox{numbackground}{\textcolor{numcolor}{%` | L249 |
| L307 | `\footnotesize\number\value{code@cnt}}}\enspace}%` | L250 |
| L308 | `\stepcounter{code@cnt}%` | L251 |
| L309 | `}%` | L252 |
| L310 | `\else` | L253（切到“无行号”分支） |
| L311 | `\typesetcomment` | L254 |
| L312 | `\def\par{%` | L255 |
| L313 | `\if@tempswa` | L256 |
| L314 | `\leavevmode\null\@@par\penalty\interlinepenalty%` | L257 |
| L315 | `\else` | L258 |
| L316 | `\@tempswatrue` | L259 |
| L317 | `\ifhmode\@@par\penalty\interlinepenalty\fi%` | L260 |
| L318 | `\fi` | L261 |
| L319 | `}%` | L262 |

  **L297 行尾的中文注释是作者自己加的说明**：“效果：行号标签向左延伸，悬挂在代码行左侧，不占用代码的缩进空间。等同于 `\hbox to 0pt{\hss 内容}`”——这是对 `\llap` 的准确注解，也是本文件里唯一的内联“教学注释”。
- **L320** `\fi` — 同 L263。
- **L321** `\obeylines` — 同 L264。
- **L322** `\ifcode@saved\input{#1}\else #1\fi` — 同 L265。
- **L323** `\endgroup` — 同 L266。
- **L324** `\end{mdframed}%` — 同 L267。
- **L325** `}%` — 同 L268。
- **L326** 注释 `%<--------------------------以上新增----->`：新增段结束标志。
- **L327** 空行（分隔下一段）。

> 为什么要“复制一份”而不是给 `\tkz@codesplit` 加个颜色参数？因为 `\tkz@code`/`\tkz@codesplit` 里的颜色是**硬编码 `\color{...}`**，原作者选择了“复制+改一行”这种最省事的做法。代价是**同一个 15 行的行号状态机在文件里出现了 4 次**（L178、L234、L291、L312 区），后续要改行号逻辑必须四处同步——这是本文件最大的维护隐患。

### 3.15 自动保存文件的命名规则（L328–L330）

```latex
\def\tkzref{\arabic{section}-\arabic{subsection}-\arabic{subsubsection}}%
\def\tkzFileSavedPrefix{tkzFile}%
\def\tkz@File@Saved@Name{\tkzFileSavedPrefix-\tkzref}%
```

- **L328** `\def\tkzref{...}`：定义“章节号串”，形如 `3-2-1`（`\arabic{section}-\arabic{subsection}-\arabic{subsubsection}`）。用它当文件名的一部分，便于对照手册位置。
- **L329** `\def\tkzFileSavedPrefix{tkzFile}`：文件名前缀，默认 `tkzFile`。
- **L330** `\def\tkz@File@Saved@Name{\tkzFileSavedPrefix-\tkzref}`：拼出完整文件名（不含 `.tex`），如 `tkzFile-3-2-1`。L348、L352、L369… 都用 `\tkz@File@Saved@Name.tex`。
- **L331** 空行。

> ⚠ 重要副作用：命名**只包含三级章节号**，所以**同一小节里写两个 `tkzexample`，会写同一个文件、后写覆盖先写**。实测（saved 模式，两个示例）确实只留下一个 `tkzFile-0-0-0.tex`（59 字节）。在 saved 模式下要保证“一小节一示例”，或者靠 `\tkzSavedCode[prefix=...]` 换前缀区分。

### 3.16 `saved` 分支：`tkzexample` 写文件再 `\input`（L332–L384）

```latex
\iftkzcodesaved
\def\tkzexample[#1]{%
\code@executetrue
\normalsize
```

- **L332** `\iftkzcodesaved`：若加载时给了 `saved` 选项（L28），走这一整支。
- **L333** `\def\tkzexample[#1]{%`：定义环境入口。`[#1]` 是**可选参数**（键列表）。注意用 `\def...[...]` 而不是 `\newenvironment`，因为这个环境的“环境体”由 fancyvrb 自己吞掉（见 L347–L348），不需要常规的 `\begin` 机制配合。
- **L334** `\code@executetrue`：默认**执行**代码（除非后面 `code only` 键关掉）。
- **L335** `\normalsize`：先把字号复位（防止上一个环境残留 `\small` 影响测量）。

```latex
\pgfkeys{/tkzexample/.cd,
          right margin        =  0pt,
          left margin         =  0pt,
          line frame width    =  0,
          inner left margin   =  0 pt,
          inner right margin  =  0 pt,
          inner top margin    =  6 pt,
          inner bottom margin =  0 pt}
\pgfqkeys{/tkzexample}{every tkzexample,#1}%
```

- **L336** `\pgfkeys{/tkzexample/.cd,`：进入键族路径（之后写键名不用前缀），准备设**这一支的默认值**。
- **L337–L343** 一行一个默认值（顺序即官方意图）：
  - **L337** `right margin = 0pt`：右外边距 0（并排布局要贴着正文宽）。
  - **L338** `left margin = 0pt`：左外边距 0。
  - **L339** `line frame width = 0`：框线宽 0——**这一行很关键**，它给 `\tkz@linewidth` 宏赋了初值，否则 L215 的 `linewidth = \tkz@linewidth` 会拿到空值让 mdframed 报错。
  - **L340** `inner left margin = 0 pt`：内左留白 0。
  - **L341** `inner right margin = 0 pt`：内右留白 0。
  - **L342** `inner top margin = 6 pt`：**上留白 6pt**——保留一点，让代码不要顶到框线上沿（视觉上更透气）。
  - **L343** `inner bottom margin = 0 pt`：下留白 0。
- **L344** `\pgfqkeys{/tkzexample}{every tkzexample,#1}%`：**先**应用 `every tkzexample`（L143 的 `width=6cm`），**再**应用用户键——所以用户写的 `width=` 会覆盖默认 6cm。

```latex
\parindent0pt
\bgroup
\VerbatimEnvironment
\killienc\begin{VerbatimOut}{\tkz@File@Saved@Name.tex}}%
```

- **L345** `\parindent0pt`：段首缩进 0（代码行不要首行缩进）。
- **L346** `\bgroup`：开一个“隐式组”。**为什么用 `\bgroup` 而不是 `\begingroup`**：因为环境体里可能包含 `\begin{tikzpicture}`、`{...}` 等，用 `\bgroup`（= `{`）能与 TeX 的分组自然嵌套；L350 的 `\egroup` 与之配对。
- **L347** `\VerbatimEnvironment`：fancyvrb 的命令，告诉它“当前是 verbatim 类环境”——于是 `\end{tkzexample}` **不会**被误当成 `\end{Verbatim}` 而提前结束。没有这一行，写文件会在第一个 `\end{...}` 处断掉。
- **L348** `\killienc\begin{VerbatimOut}{\tkz@File@Saved@Name.tex}}%`：
  - `\killienc`（L535–L539 构造）：把 128–255 号字符全设成 catcode 12，保证 UTF-8 中文/重音字母等**高位字节原样写进文件**、不被当特殊符号；
  - `\begin{VerbatimOut}{文件名}`：fancyvrb 的“边读边写”环境——从这里开始，**环境体的每个字符被逐字写进 `tkzFile-<章节号>.tex`**，同时不排版。
  - 行尾 `}` 关闭 `\def\tkzexample` 的定义。
- **L349** `\def\endtkzexample{\end{VerbatimOut}%`：环境结束时的动作开始——先关闭写入。
- **L350** `\egroup`：与 L346 的 `\bgroup` 配对。
- **L351** `\ifcode@execute`：是否要真正执行一遍生成图。

```latex
\setbox\tkzexamplebox=\hbox{\input{\tkz@File@Saved@Name.tex}}%
\ifdim\wd\tkzexamplebox>\tkzexamplewidth%
   \gdef\code@mid{\parskip2pt\par}%
   \gdef\code@width{\linewidth}%
\else
     \ifdim\tkz@hsep=0pt
        \gdef\code@mid{\hfill}%
     \else
         \gdef\code@mid{\hskip\tkz@hsep}%
     \fi
      \gdef\code@width{\linewidth-1.5em-\tkz@hsep-\tkzexamplewidth}%
    \fi
```

- **L352** `\setbox\tkzexamplebox=\hbox{\input{文件}}%`：**执行**——把刚写的文件读回来，在水平盒里跑一遍 tikz，图就画出来装进盒子；同时得到它的**实际宽度**。这就是“写盘 + 立即读回”的闭环。注意：`\input` 时用的是**正常类别码**（此时不在 L169 的 `\dospecials` 作用域内），所以代码真的执行、注释真的被当注释跳过。
- **L353** `\ifdim\wd\tkzexamplebox>\tkzexamplewidth%`：**布局判定**——图的实测宽度是否超过预算（默认 6cm）。
- **L354** `\gdef\code@mid{\parskip2pt\par}%`：超宽 → 代码与图之间放**段落断行**（改上下排列），并加 2pt 段距。
- **L355** `%   \hrule`：被注释掉的一条分隔线（原作者试过“中间画条线”，最终没启用）。
- **L356** `%\def\code@mid{\hfill}%`：被注释掉的另一个方案（超宽时仍用 `\hfill` 撑开）——留着作历史痕迹。
- **L357** `\gdef\code@width{\linewidth}%`：超宽时**代码占整行宽**（上下排，各占满一行）。
- **L358** `\else`：放得下 → 并排。
- **L359** `\ifdim\tkz@hsep=0pt`：如果没设水平间距（默认 0）。
- **L360** `\gdef\code@mid{\hfill}%`：代码与图之间用 `\hfill` **弹性撑满**——把图推到最右边、代码留在左边。
- **L361** `\else`。
- **L362** `\gdef\code@mid{\hskip\tkz@hsep}%`：设了间距 → 用固定水平空白 `\hskip\tkz@hsep`（比如 2pt 紧贴）。注意此时**没有弹性空白**，所以布局靠 L364 的宽度算式精确配平。
- **L363** `\fi`。
- **L364** `\gdef\code@width{\linewidth-1.5em-\tkz@hsep-\tkzexamplewidth}%`：**并排时给代码栏的宽度** = 整行宽 − 1.5em（留给代码外框/缩进的余量）− 间距 − 图形预算宽度。用 `calc` 宏包才能这样写算式。
- **L365** `\fi`：结束宽度判定。

```latex
     \par\noindent
     \code@savedtrue
       \ifcode@overhang
         \tkz@frameset{codebackground}{\tkz@code{\tkz@File@Saved@Name.tex}}%
      \else
           \tkz@frameltxset{graphicbackground}{\tkz@result}%
       \fi
```

- **L366** `\par\noindent`：另起一段、不缩进（示例整体从左边距开始）。
- **L367** `\code@savedtrue`：**告诉 `\tkz@code`：“我的参数是文件名，请 `\input`”**（对应 L209）。
- **L368** `\ifcode@overhang`：布局方向分支。
- **L369** `\tkz@frameset{codebackground}{\tkz@code{文件名}}%`：overhang 时**代码在前**——先排代码框（底色 `codebackground`），内容是 `\tkz@code{文件}`。
- **L370** `\else`。
- **L371** `\tkz@frameltxset{graphicbackground}{\tkz@result}%`：默认布局**图形在前**（左侧），底座 `graphicbackground`，内容是 `\tkz@result`（取用 L352 装的盒子）。
- **L372** `\fi`。
- **L373** `\else% pas de code    pas clair`：不执行（`code only`）分支。**法文注释直译：“没有代码（此处）不清晰”**——作者自己都觉得这段逻辑别扭（后文会看到原因）。
- **L374** `\gdef\code@mid{\hfill}%`。
- **L375** `\gdef\code@width{\linewidth}%`：只排代码 → 占整行。
- **L376** `\gdef\code@end{}%`：定义一个空宏（全文未使用，遗留）。
- **L377** `\fi% fin pas de code`：法文“结束‘无代码’分支”。
- **L378** `\code@mid`：**在这里**决定代码与图之间放什么（`\hfill` / `\hskip` / `\par`），也就是“先排的那一半”与“后排的那一半”之间的粘合剂。
- **L379** `\ifcode@overhang\tkz@frameltxset{graphicbackground}{\tkz@result}%`：overhang 时**补排图形**（此时图在右侧）。
- **L380** `\else`。
- **L381** `\tkz@frameset{codebackground}{\tkz@code{\tkz@File@Saved@Name.tex}}%`：默认时**补排代码**（代码在右侧）。
- **L382** `\fi`。
- **L383** `\tkz@below`：示例后的间隔（L151，默认 `\par`）。
- **L384** `}%`：`\def\endtkzexample` 结束。

> 这段的**真实缺陷**（后文第七节详述）：`code only` + `overhang` 组合时，两处分支都不排代码（L379 只排空图、L381 只在非 overhang 时才执行），**结果什么都不显示**（实测 F）。L373 的法文注释其实就是在承认这一点。

### 3.17 默认分支：`tkzexample` 现场捕获（L385–L455）

```latex
\else% end of code saved code et result ?
\def\tkzexample[#1]{%
\begingroup
\code@executetrue
```

- **L385** `\else%...`：未给 `saved` 选项 → 走现场捕获分支。法文注释“已保存代码的结束？代码与结果？”（也是作者的自我疑问）。
- **L386** `\def\tkzexample[#1]{%`：定义环境入口（可选参数 = 键）。
- **L387** `\begingroup`：**外层组**，与 L454 的 `\endgroup` 配对，用来包住整个示例。
- **L388** `\code@executetrue`：默认执行。

```latex
\pgfkeys{/tkzexample/.cd,
          right margin        =  0pt,
          left margin         =  0pt,
          line frame width    =  0,
          inner left margin   =  0 pt,
          inner right margin  =  0 pt,
          inner top margin    =  6 pt,
          inner bottom margin =  0 pt,}
\pgfqkeys{/tkzexample}{every tkzexample,#1}%
\parindent0pt
```

- **L389–L396** 默认键值，与 L336–L343 **完全相同**，逐行为：
  - **L389** `\pgfkeys{/tkzexample/.cd,`：进入键族路径
  - **L390** `right margin = 0pt`：右外边距 0（同 L337）
  - **L391** `left margin = 0pt`：左外边距 0（同 L338）
  - **L392** `line frame width = 0`：框线宽 0，即给宏 `\tkz@linewidth` 赋初值（同 L339）
  - **L393** `inner left margin = 0 pt`：框内左留白 0（同 L340）
  - **L394** `inner right margin = 0 pt`：框内右留白 0（同 L341）
  - **L395** `inner top margin = 6 pt`：框内上留白 6pt（同 L342）
  - **L396** `inner bottom margin = 0 pt,}`：框内下留白 0，并关闭 `\pgfkeys`（同 L343）
- **L397** `\pgfqkeys{/tkzexample}{every tkzexample,#1}%`：先默认样式、再用户键（用户优先）。
- **L398** `\parindent0pt`：段首不缩进。

```latex
\begingroup
%\tkz@above
\let\do\@makeother
\dospecials
\obeylines
\@vobeyspaces
\catcode`\%=13 %
\catcode`\^^M=13 %
\find@tkzexample}% #1 est tout ce qui se trouve dans l'environnement
```

- **L399** `\begingroup`：**内层组**，与 L409 的 `\endgroup` 配对——专门用来“承载临时类别码”。为什么要分内外两层？因为捕获完原文后要**先恢复类别码**（L409）才能继续排版和 `\scantokens`，而外层组还要继续包住后面的整个过程（L454 才关）。
- **L400** `%\tkz@above`：**被注释掉**的“示例上方间距”→ 这就是 `above skip` 键（L129）实际失效的原因。
- **L401** `\let\do\@makeother`：把 `\do` 指向“改类别码为 12”。
- **L402** `\dospecials`：把所有特殊字符设为普通字符。**这一步决定了环境体会被“当字面读”**——`\draw`、`{`、`}`、`%`、`\` 全变成普通字符。
  - 微妙之处：`{`、`}` 变成 catcode 12 后，**环境体内的花括号不再分组**，这也正是为什么必须靠 L399 的 `\begingroup` 来“兜住”后续操作。
- **L403** `\obeylines`：换行设 active（`^^M` 成为可定义的宏）。
- **L404** `\@vobeyspaces`：空格 active 且保留（缩进可见）。
- **L405** ``\catcode`\%=13``：`%` 设 active —— 这样它才能被子 `\commenthandler` / `\typesetcomment` 重新定义（L81/L84）。**如果这一行不写，`%` 会是 catcode 14，注释在捕获阶段就被 TeX 按行吞掉，代码框里将看不到注释。**
- **L406** ``\catcode`\^^M=13``：换行再明确设 active（与 `\obeylines` 等价，双保险）。
- **L407** `\find@tkzexample}%`：**调用** L55 定义的捕获宏——“把到字面 `\end{tkzexample}` 为止的全部内容收进 `#1`，然后执行 `\endoftkzexample{#1}`”。行尾法文注释：“#1 就是环境里的全部内容”。这里的 `}` 关闭 `\def\tkzexample`。

```latex
\def\endoftkzexample#1{%
\endgroup
\ifcode@execute % et \fcode@save ??
  \setbox\tkzexamplebox=\hbox{%
        {\commenthandler
         \protected@xdef\code@temp{#1}}%
  \catcode`\^^M=9 %
  {\ignorespaces\code@preadd\code@pre
   \expandafter\scantokens\expandafter{\code@temp\ignorespaces}%
   \code@post\code@postadd\ignorespaces}%
  }%
```

- **L408** `\def\endoftkzexample#1{%`：接收捕获到的原文。
- **L409** `\endgroup`：**先关内层组**——把 `\`、`{`、`}`、`%`、`^^M` 的类别码**恢复成正常**。这是后面能重新执行的前提。
- **L410** `\ifcode@execute % et \fcode@save ??`：是否执行（法文注释“以及代码保存？”是作者疑问）。
- **L411** `\setbox\tkzexamplebox=\hbox{%`：在水平盒里执行，同时量宽度（同 L352 的思路，但这里是“现场”而非读文件）。
- **L412–L413** `{\commenthandler \protected@xdef\code@temp{#1}}%`：**净化 + 存串**两步：
  - `\commenthandler`（L81）：把 active `%` 改成“吞到行末”的宏；
  - `\protected@xdef\code@temp{#1}`：把 `#1` 展开后存进 `\code@temp`——因为此时 `\` 已是 catcode 12，`\draw` 只是五个普通字符，**不会**被展开成 tikz 命令，所以 `\xdef` 是安全的（这点极易误解，是本文件的关键技巧）。
  - 结果：`\code@temp` 是一串“去掉了注释的纯字符”。
- **L414** ``\catcode`\^^M=9 %``：把字符 13 的类别码设为 **9（忽略）**——重扫时换行被无视，**不会**产生 `\par`。这既避免了“段落出现在盒子里”的报错，也让空行被安全吞掉（实测 saved 分支有空行也没事，非 saved 分支更稳）。
- **L415–L417** `{\ignorespaces\code@preadd\code@pre \expandafter\scantokens\expandafter{\code@temp\ignorespaces} \code@post\code@postadd\ignorespaces}%`：
  - `\ignorespaces`：吃掉前导空格；
  - `\code@preadd\code@pre`：执行**外层包装**（`latex` 键的 `\begin{minipage}`、`vbox` 键的 `\vbox\bgroup`）与**前置钩子**（`pre` 键）；
  - `\expandafter\scantokens\expandafter{\code@temp\ignorespaces}`：**重新分词并执行**。`\scantokens` 把令牌串当成“从文件读入的文本”重新扫描——此时类别码已恢复正常，于是 `\` 又变回转义符、`\draw` 又变成命令。双重 `\expandafter` 的作用是让 `\code@temp` 先展开成它存的内容再交给 `\scantokens`；
  - `\code@post\code@postadd`：后置钩子与**外层右包装**（`\end{minipage}`、`\egroup`），必须与 `\code@preadd` 严格配对；
  - `\ignorespaces`：吃掉尾部空格。
- **L418** `}%`：关闭 `\hbox`（此时盒子已装好图，`\wd` 可读）。

> 这 8 行（L411–L418）是全包**最核心的执行机制**：一次“降级为字符”（L401–L406）→ 一次“升回为命令”（L409 + L416）。理解这两步，就看懂了整个宏包。

```latex
  \ifdim\wd\tkzexamplebox>\tkzexamplewidth
     \def\code@mid{\par}%
     \def\code@width{\linewidth-6pt}%
  \else
     \ifdim\tkz@hsep=0pt
        \def\code@mid{\hfill}%
     \else
         \def\code@mid{\hskip\tkz@hsep}%
     \fi%
      \def\code@width{\linewidth-1.5em-\tkz@hsep-\tkzexamplewidth}%
  \fi%
```

- **L419** `\ifdim\wd\tkzexamplebox>\tkzexamplewidth`：布局判定（图宽 vs 预算）。
- **L420** `\def\code@mid{\par}%`：超宽 → 上下排（`\par` 断行；此处没有 saved 分支的 `\parskip2pt`，纯断行）。
- **L421** `\def\code@width{\linewidth-6pt}%`：超宽 → 代码宽 = 整行宽 − 6pt（左右各留 3pt）。
- **L422** `\else`。
- **L423** `\ifdim\tkz@hsep=0pt`：无自定义间距。
- **L424** `\def\code@mid{\hfill}%`：弹性撑开。
- **L425** `\else`。
- **L426** `\def\code@mid{\hskip\tkz@hsep}%`：固定间距。
- **L427** `\fi%`。
- **L428** `\def\code@width{\linewidth-1.5em-\tkz@hsep-\tkzexamplewidth}%`：并排时给代码的宽度（同 L364）。
- **L429** `\fi%`。

```latex
   \par\noindent
   \ifcode@overhang
        \tkz@frameset{codebackground}{\tkz@code{#1}}%
   \else
        \tkz@frameltxset{graphicbackground}{\tkz@result}%
    \fi
\else% pas de code execute
      \def\code@mid{}%
      \def\code@width{\linewidth-6pt}%
      \def\code@end{}%
   \fi% fin pas de code
```

- **L430** `\par\noindent`：另段、不缩进。
- **L431** `\ifcode@overhang`：布局方向。
- **L432** `\tkz@frameset{codebackground}{\tkz@code{#1}}%`：overhang → **代码在前**（注意这里 `#1` 是原文，且 `\code@saved` 是假 → 走 L209 的 `\else` 分支直接排）。
- **L433** `\else`。
- **L434** `\tkz@frameltxset{graphicbackground}{\tkz@result}%`：默认 → **图形在前**（左）。
- **L435** `\fi`。
- **L436** `\else% pas de code execute`：不执行分支（法文“没有执行代码”）。
- **L437** `\def\code@mid{}%`：不需要“粘合剂”（只有一块内容）。
- **L438** `\def\code@width{\linewidth-6pt}%`。
- **L439** `\def\code@end{}%`：空宏，未使用（遗留）。
- **L440** `\fi% fin pas de code`。

```latex
    \code@mid%
    \ifcode@overhang%
       \ifcode@execute\tkz@frameltxset{graphicbackground}{\tkz@result}\fi
    \else%
\ifcode@execute\tkz@frameset{codebackground}{\tkz@code{#1}}\else
  \par\vskip1em
  \tkz@codesplit{#1}
  %\tkz@frameset{codebackground}{\tkz@code{#1}}%
\fi
    \fi
   \tkz@below
  \end{tkzexample}%
}%
\def\endtkzexample{\endgroup}%
```

- **L441** `\code@mid%`：插入“粘合剂”（`\hfill` / `\hskip` / `\par` / 空）。
- **L442** `\ifcode@overhang%`：overhang 分支——补排**图形**（此时图在右）。
- **L443** `\ifcode@execute\tkz@frameltxset{graphicbackground}{\tkz@result}\fi`：只有当真的执行了才排图（否则盒子是空的）。**注意 `\tkz@result` 会“取用”盒子**，所以这一句在整条路径里只能出现一次。
- **L444** `\else%`：默认分支——补排**代码**。
- **L445** `\ifcode@execute\tkz@frameset{codebackground}{\tkz@code{#1}}\else`：执行过 → 排代码（底色框）；没执行 → 走 `\else`。
- **L446** `\par\vskip1em`：`code only` 时先断行并留 1em 垂直空白（让代码框和上下文分开）。
- **L447** `\tkz@codesplit{#1}`：`code only` 时用 **mdframed 整宽代码框**（L214 的宏）——这就是为什么 `[code only,small]` 的代码是整行宽、并且能看到缩进（实测 C）。
- **L448** `%\tkz@frameset{codebackground}{\tkz@code{#1}}%`：被注释掉的“另一种画法”（不用 mdframed，改用底色框）——历史痕迹，可忽略。
- **L449** `\fi`：结束 L445 的条件。
- **L450** `\fi`：结束 L442 的条件。
- **L451** `\tkz@below`：示例后的间隔（默认 `\par`）。
- **L452** `\end{tkzexample}%`：**触发环境结束**——这会调用 L454 定义的 `\endtkzexample`。
- **L453** `}%`：`\def\endoftkzexample` 结束。
- **L454** `\def\endtkzexample{\endgroup}%`：环境结束动作 = 关闭 L387 的外层组。
- **L455** `\fi`：结束 L332 的 `\iftkzcodesaved` 大分支。
- **L456** 分隔注释。

> 顺带指出与 L379 同一个缺陷：`code only` + `overhang` 时，L443 的 `\ifcode@execute` 为假 → 什么都不排（实测 F 确认）。修复很简单：把 L437–L439 与 L443 的条件改成“没执行就排代码”。

### 3.18 `tkzltxexample` 的键值表（L457–L487）

`tkzltxexample` 只排 LaTeX 源码、不画图，所以键表**没有** `execute code` / `graphic` / `frame tex` / `above skip` 这些与图有关的项。

```latex
\pgfqkeys{/tkzltxexample}{%
  width/.code                = {\setlength\tkzltxexamplewidth{#1}},
  code/.code                 = {\colorlet{codeonlybackground}{#1}},
  show num/.is if            =  num@show,
  num/.code                  = {\num@showtrue\setcounter{code@cnt}{1}},
  global  num/.code          = {\num@showtrue},
  numcolor/.code             = {\colorlet{numcolor}{#1}},
  numbkgcolor/.code          = {\colorlet{numbackground}{#1}},
  normal/.code               = {\def\code@size{\normalsize}},
  small/.code                = {\def\code@size{\small}},
  very  small/.code          = {\def\code@size{\footnotesize}},
  ...
```

- **L457** `\pgfqkeys{/tkzltxexample}{%`：开第二个键族（与 `/tkzexample` 相互独立）。
- **L458** `width/.code = {\setlength\tkzltxexamplewidth{#1}}`：设置 `\tkzltxexamplewidth`。**注意：这个长度在本文件里从未被读取**（只有 L458 写、L495 声明），所以 `width` 键对 `tkzltxexample` **实际无效**（详见第七节）。
- **L459** `code/.code = {\colorlet{codeonlybackground}{#1}}`：改代码框底色（注意这里改的是 `codeonlybackground`，而 `/tkzexample` 的 `code` 键改的是 `codebackground`——**两组键同名不同义**，容易踩坑）。
- **L460** `show num/.is if = num@show`：布尔开关，绑定 `\ifnum@show`。
- **L461** `num/.code`：开编号并**从 1 重来**。
- **L462** `global  num/.code = {\num@showtrue}`：接着编号（不重置）。
- **L463** `numcolor/.code`：行号字色。
- **L464** `numbkgcolor/.code`：行号底色。
- **L465** `normal/.code`：正常字号。
- **L466** `small/.code`：小字号。
- **L467** `very  small/.code`：脚注字号（同样是“两个空格”的键名坑）。
- **L468** `right margin/.code`：右外边距（mdframed）。
- **L469** `left margin/.code`：左外边距。
- **L470** `inner left margin/.code`：框内左留白。
- **L471** `inner right margin/.code`：框内右留白。
- **L472** `inner top margin/.code`：框内上留白。
- **L473** `inner bottom margin/.code`：框内下留白。
- **L474** `line frame width/.code`：框线宽（赋给宏 `\tkz@linewidth`）。
- **L475** `hsep/.code = {\def\tkz@hsep{#1}}`：用 **`\def` 而不是 `\setlength`**（与 L131 不一致），且 `tkzltxexample` 布局里根本不用 `\tkz@hsep` → 该键无效且类型不一致（若同时设置会影响后续 `\setlength\tkz@hsep` 的场合）。
- **L476** `typeset listing/.code = {#1}`：**直接执行**用户给的内容。是个“逃生舱”钩子——可以在键的位置跑任意代码（如 `\lstset{...}`），与 pgf/tikz 的 `.code` 用法一致。
- **L477** `frame code/.code = {\def\tkz@frameset{\fcolorbox{#1}}}`：给代码框加边框（柯里化技巧，同 L127）。虽然 `tkzltxexample` 实际用的是 `\tkz@codesplitt`（mdframed，不读 `\tkz@frameset`），所以**这条在这里也是无效的**。
- **L478** `ignorespaces/.code = {\let\@gobble@till@return = \@gobble@till@return@ignore}`：把“吞注释”的宏换成“吞完还忽略空格”的版本（L83）。即：注释去掉且不留空行。
- **L479** 续 L478。（这两行合起来是一个 `.code`。）
- **L480** ``leave comments/.code = {\def\code@catcode@hook{\catcode`\%=12}%``：定义“类别码钩子”——把 `%` 改回 catcode 12（普通字符）。
- **L481** `\let\commenthandler=\relax%`：禁用“吞注释”的 handler。
- **L482** `\let\typesetcomment=\relax}`：禁用“排注释”的 handler。两行合起来的效果：**注释按普通文字原样排出来**（不是斜体、不上色），因为 `%` 只是个普通字符了。这个钩子由 L518 执行。
- **L483** `every tkzltxexample/.style = {width=8cm}`：默认样式（width 8cm，但因 L458 的值没人用，实际无效果）。
- **L484–L486** `vbox/.code`（3 行一条键）：
  ```latex
  vbox/.code = {\def\code@preadd{\noindent
               \vbox\bgroup\setlength{\hsize}{\linewidth}}%
               \def\code@postadd{\egroup}}%
  ```
  - **L484** `\def\code@preadd{\noindent`：左包装开始 + 取消缩进（同 L138）。
  - **L485** `\vbox\bgroup\setlength{\hsize}{\linewidth}}%`：开竖直盒并把盒内行宽设为整行宽（注意这里**没有** `-6pt`，与 L140 不同），随后闭合 `\code@preadd`。
  - **L486** `\def\code@postadd{\egroup}}%`：右包装 = 关闭竖直盒，并结束整条键。
  但 `tkzltxexample` **从不执行代码**（它只调 `\tkz@codesplitt`，那里面没有 `\code@preadd`），所以这个键**也是无效的**（纯复制过来的死键）。
- **L487** `}%`：结束键表。

### 3.19 默认值与长度盒子（L488–L496）

```latex
\def\code@size{}%
% \def\code@pre{}
\def\code@post{}%
\def\code@pre{}%
\def\code@post{}%
\def\code@catcode@hook{}%
```

- **L488** `\def\code@size{}`：字号默认继承（同 L145）。
- **L489** `% \def\code@pre{}`：**被注释掉**的一行——下面 L491 又定义了同样的东西，属重复/历史残留。
- **L490** `\def\code@post{}`：执行后钩子清空。
- **L491** `\def\code@pre{}`：执行前钩子清空（与 L489 重复，实际生效的是这一行）。
- **L492** `\def\code@post{}`：**再次**定义 `\code@post`（与 L490 完全重复；无害，但说明这段是从别处拼接来的，可清理）。
- **L493** `\def\code@catcode@hook{}`：类别码钩子默认空；`leave comments` 键（L480）会把它设成 ``\catcode`\%=12``，由 L518 执行。

```latex
\newdimen\tkzltxexamplewidth
\newbox\tkzltxexamplebox
```

- **L494** 空行（分隔）。
- **L495** `\newdimen\tkzltxexamplewidth`：声明“tkzltxexample 宽度”寄存器（**声明了但没人读**，见 L458）。
- **L496** `\newbox\tkzltxexamplebox`：声明盒子（**声明了但全文没用过**，遗留）。注意 `\tkzltxexample` 用的是共用的 `\code@width` 之类，并不需要这个盒子。
- **L497** 空行（分隔下一段）。

### 3.20 `tkzltxexample` 环境本体（L498–L531）

```latex
\def\tkzltxexample[#1]{%
\begingroup
\pgfkeys{/tkzltxexample/.cd,
          right margin        =  0pt,
          left margin         =  0pt,
          line frame width    =  0pt,
          inner left margin   =  0 pt,
          inner right margin  =  0 pt,
          inner top margin    =  6 pt,
          inner bottom margin =  0 pt,}
\pgfqkeys{/tkzltxexample}{every tkzltxexample,#1}%
```

- **L498** `\def\tkzltxexample[#1]{%`：定义环境入口（可选参数 = 键）。
- **L499** `\begingroup`：外层组，与 L531 的 `\endgroup` 配对。
- **L500** `\pgfkeys{/tkzltxexample/.cd,`：进入 `tkzltxexample` 键路径。
- **L501** `right margin = 0pt`：右外边距 0。
- **L502** `left margin = 0pt`：左外边距 0。
- **L503** `line frame width = 0pt`：框线宽 0（同样给 `\tkz@linewidth` 赋初值）。
- **L504** `inner left margin = 0 pt`：内左留白 0。
- **L505** `inner right margin = 0 pt`：内右留白 0。
- **L506** `inner top margin = 6 pt`：内上留白 6pt（与 `tkzexample` 一致）。
- **L507** `inner bottom margin = 0 pt`：内下留白 0。
- **L508** `\pgfqkeys{/tkzltxexample}{every tkzltxexample,#1}%`：默认样式 + 用户键。

```latex
\vspace{-1em}
\parindent0pt
\begingroup%
\let\do\@makeother
\dospecials
\obeylines
\@vobeyspaces
\catcode`\%=13 %
\catcode`\^^M=13 %
\code@catcode@hook%
\relax%
\find@tkzltxexample}
```

- **L509** `\vspace{-1em}`：**负 1em 垂直位移**——抵消示例前的空行/段距，让代码框贴紧上文（这是排版微调，避免“上下都空一大截”）。
- **L510** `\parindent0pt`：段首缩进 0。
- **L511** `\begingroup%`：内层组，与 L522 的 `\endgroup` 配对（专门承载临时类别码，同 L399 的设计）。
- **L512** `\let\do\@makeother`：`\do` → 改类别码为 12。
- **L513** `\dospecials`：所有特殊字符降为普通字符。
- **L514** `\obeylines`：一行 = 一段。
- **L515** `\@vobeyspaces`：空格保留。
- **L516** ``\catcode`\%=13 %``：`%` 设 active（为了能调用 L480–L482 的钩子/处理逻辑）。
- **L517** ``\catcode`\^^M=13 %``：换行 active。
- **L518** `\code@catcode@hook%`：执行类别码钩子——**`leave comments` 时这里把 `%` 改回 12**，于是注释当普通文字原样排出（且 L481–L482 已禁用两个 handler）。
- **L519** `\relax%`：空操作，切断可能的多余记号（防御性写法）。
- **L520** `\find@tkzltxexample}`：调用 L64 的捕获宏，把到字面 `\end{tkzltxexample}` 之前的内容抓进 `#1`。

```latex
\def\endoftkzltxexample#1{%
\endgroup%
\def\code@end{}%
\par\vskip1em
\tkz@codesplitt{#1}%
\par
\code@post
\end{tkzltxexample}%
}%

\def\endtkzltxexample{\endgroup}
```

- **L521** `\def\endoftkzltxexample#1{%`：接收捕获的原文。
- **L522** `\endgroup%`：关内层组，恢复类别码（之后虽然不用执行代码，但排版时字体/颜色恢复正常环境更安全）。
- **L523** `\def\code@end{}%`：定义空宏（未使用，遗留）。
- **L524** `\par\vskip1em`：断行并留 1em 间距。
- **L525** `\tkz@codesplitt{#1}%`：**用红色（`textcodecolors`）的 mdframed 框排版代码**——这是 `tkzltxexample` 与 `tkzexample` 在显示上的唯一区别（实测 E）。
- **L526** `\par`：框后断段。
- **L527** `\code@post`：执行后钩子（这里只是占位，`tkzltxexample` 不会执行代码）。
- **L528** `\end{tkzltxexample}%`：触发环境结束。
- **L529** `}%`：`\def\endoftkzltxexample` 结束。
- **L530** 空行。
- **L531** `\def\endtkzltxexample{\endgroup}`：环境结束动作 = 关闭 L499 的外层组。
- **L532、L533、L534** 三个空行（文件里用于分隔下一段“`\killienc`”的视觉留白）。

### 3.21 `\killienc` 与 `\tkzSavedCode`（L535–L554）

```latex
\newcommand\killienc{}
\@tempcnta128
\@whilenum\@tempcnta<\@cclvi\do{%
  \edef\killienc{\killienc\catcode\the\@tempcnta=12}%
  \advance\@tempcnta\@ne}
```

- **L535** `\newcommand\killienc{}`：先定义一个空宏占名（后面会不断“自我追加”）。
- **L536** `\@tempcnta128`：临时计数器置 128（0x80，即 ASCII 之外的**第一个高位字节**）。
- **L537** `\@whilenum\@tempcnta<\@cclvi\do{%`：循环条件——`\@cclvi` 是 LaTeX 内部常数 **256**，即“128 ≤ n < 256”共 128 个字节。
- **L538** `\edef\killienc{\killienc\catcode\the\@tempcnta=12}%`：**每次把自身展开并追加一段 `\catcode n=12`**。循环 128 次后，`\killienc` 变成一长串：
  `\catcode128=12 \catcode129=12 … \catcode255=12`
- **L539** `\advance\@tempcnta\@ne`：计数器加 1（`\@ne` = 1）。
- **用途**：执行 `\killienc` 就把所有高位字节变成“普通字符”。这对 `VerbatimOut`（L348、L553）至关重要——否则 UTF-8 中文的字节、以及 8 位编码的重音字母可能被当成特殊记号，写文件时出错或丢字符。

```latex
\def\tkz@ref{\arabic{section}-\arabic{subsection}-\arabic{subsubsection}}
\def\tkz@File@Saved@Name{\tkzFileSavedPrefix-\tkz@ref}
\pgfkeys{
/tkzsavedcode/.cd,
  prefix/.code    = {\def\tkzFileSavedPrefix{#1}}}
```

- **L540** 空行（分隔 `\killienc` 与命名规则两段）。
- **L541** `\def\tkz@ref{...}`：**重新定义** `\tkz@ref`——与 L328 的 `\tkzref` 内容相同，但这里是新名字（下划线命名）。
- **L542** `\def\tkz@File@Saved@Name{\tkzFileSavedPrefix-\tkz@ref}`：**重新定义**完整文件名——注意用的是 `\tkzFileSavedPrefix` 宏（而不是 L329 的固定值），这样 `prefix` 键才能生效。**由于它覆盖了 L330 的同名定义，L328–L330 三段实际上已成“死代码”**（同名 `\tkz@File@Saved@Name` 只保留最后一次定义；`\tkzref` 则无人引用）。
- **L543** `\pgfkeys{`：开键表（注意不是 `\pgfqkeys`，而是 `\pgfkeys` 直接给路径）。
- **L544** `/tkzsavedcode/.cd,`：进入 `tkzsavedcode` 路径。
- **L545** `prefix/.code = {\def\tkzFileSavedPrefix{#1}}}`：定义 `prefix` 键，改文件名前缀（用于避免 L328–L330 提到的“同小节覆盖”问题）。
- **L546** 空行（分隔键表与命令定义）。

```latex
\newcommand{\tkzSavedCode}[1][]{%
\pgfkeys{%
tkzsavedcode/.cd,
  prefix  = tkzFile}
\pgfqkeys{/tkzsavedcode}{#1}
\renewenvironment{tkzexample}[1][]{%
\killienc\VerbatimOut{\tkz@File@Saved@Name.tex}}{%
\endVerbatimOut}}
```

- **L547** `\newcommand{\tkzSavedCode}[1][]{%`：定义命令，**可选参数**（键列表），默认空。
- **L548–L550** `\pgfkeys{ tkzsavedcode/.cd, prefix = tkzFile}`：**每次调用都先把前缀复位成 `tkzFile`**（避免上一次的 `prefix` 残留），逐行为：
  - **L548** `\pgfkeys{%`：开始设置
  - **L549** `tkzsavedcode/.cd,`：进入 `tkzsavedcode` 路径
  - **L550** `prefix  = tkzFile}`：把前缀写回 `tkzFile`（注意 `prefix` 后是两个空格，只是对齐用，pgfkeys 会裁掉）
- **L551** `\pgfqkeys{/tkzsavedcode}{#1}`：应用用户给的键（如 `\tkzSavedCode[prefix=mycode]`）。
- **L552** `\renewenvironment{tkzexample}[1][]{%`：**重定义** `tkzexample` 环境——注意它仍然接受一个可选参数（但**函数体里没用 `#1`**，即键被静默忽略）。
- **L553** `\killienc\VerbatimOut{\tkz@File@Saved@Name.tex}}{%`：环境开始 = 高位字节降级 + **开始逐字写文件**（不排版）。
- **L554** `\endVerbatimOut}}`：环境结束 = 关闭写文件。**净效果**：这段代码之后，文档里所有 `\begin{tkzexample}…\end{tkzexample}` 都**只导出源码、不出图**——用于“代码与手册分离”的批量导出流程。
- **L555** 空行（分隔下一段“尾部”注释）。

### 3.22 尾部（L556–L562）

```latex
% \renewenvironment{tkzexample}[1][]{%
%  \killienc  \VerbatimOut{tkzeuc-\tkzref.tex}%
%   }{%
% \endVerbatimOut
% }
% \fi
\endinput
```

- **L556–L559** 被注释掉的**旧版** `\tkzSavedCode` 实现（4 行）：
  - **L556** `% \renewenvironment{tkzexample}[1][]{%`：旧版同样是 `\renewenvironment`
  - **L557** `%  \killienc  \VerbatimOut{tkzeuc-\tkzref.tex}%`：文件名曾是 `tkzeuc-<章节号>.tex`（前缀 `tkzeuc`，而非现在的 `tkzFile`）
  - **L558** `%   }{%`：旧版环境结束部分的开始
  - **L559** `% \endVerbatimOut`：旧实现的结尾（关闭写文件）
  保留作历史参考，也印证了命名规则从 `tkzeuc-…` 演变为 `tkzFile-…`。
- **L560** `% }`：旧实现的右括号（被注释）。
- **L561** `% \fi`：注释掉的 `\fi`——说明当前代码曾被 `\if...` 包裹过，是结构重排后的残留。
- **L562** `\endinput`：**停止读入本文件**。写在文件末尾是标准做法，作用是让 TeX 不再往后读（若后面有意外内容会被忽略）。

---

## 四、五个核心机制专题

### 4.1 catcode：一次“降级”，一次“升级”

| 阶段 | 位置 | 做了什么 | 效果 |
|---|---|---|---|
| 捕获 | L401–L406 | `\dospecials` 把 `\ { } $ & # ^ _ % ~` 设为 catcode 12；`%`、`^^M` 另设 active | 环境体变成长串“普通字符”+ active 记号，**原样**保留 |
| 显示 | L169–L174 / L225–L230 | `\dospecials` + `\obeylines` + `\@vobeyspaces` | 排出来时字面照排（`\draw` 只是五个字），行=段，空格可见 |
| 执行 | L409 + L414 + L416 | `\endgroup` 恢复类别码 → `^^M` 设 9 → `\scantokens` 重扫 | “字符”重新变成“命令”，真正画出图 |

**关键理解**：`\scantokens` 是唯一能“把 token 串当作文本重新分词”的手段；没有它，捕获到的字面内容永远无法执行。这就是 L43–L46 强制要求 e-TeX 引擎的原因。

### 4.2 行号 `\llap`：零宽悬挂

```latex
\llap{\colorbox{numbackground}{\textcolor{numcolor}{\footnotesize\number\value{code@cnt}}}\enspace}\stepcounter{code@cnt}
```

- `\llap{...}` = `\hbox to 0pt{\hss ...}`：**占 0 宽度，内容向左溢出**。
- 因此行号印在代码行**左边**，**不占**代码的缩进空间——代码的缩进（`\@vobeyspaces` 保留的空格）不会被行号挤走。作者在 L297 的中文注释里明确写的就是这个意思。
- `\stepcounter` 放在印号**之后**，所以显示的是“加 1 之前”的值（`num` 键设 1 → 第一行显示 1）。
- 行号由 `\everypar` 逐段插入，而 `\everypar` 在段落开始后会被 TeX 清空，所以 `\par` 定义里**每次都要重设一次 `\everypar`**（L191、L247、L304）——这是这段代码看起来啰嗦的根本原因。

### 4.3 布局判定（三选一）

| 条件 | `\code@mid` | `\code@width` | 结果 |
|---|---|---|---|
| 图宽 > `\tkzexamplewidth`（默认 6cm） | `\par`（saved 分支是 `\parskip2pt\par`） | `\linewidth`（saved）/ `\linewidth-6pt`（默认） | **上下堆叠**：图在上、码在下（实测 G） |
| 放得下 且 `hsep=0pt` | `\hfill` | `\linewidth-1.5em-\tkz@hsep-\tkzexamplewidth` | **并排**：图左、码右（实测 A） |
| 放得下 且 `hsep>0pt` | `\hskip\tkz@hsep` | 同上 | 并排，间距固定 |
| `overhang` 为真 | 同上 | 同上 | **顺序对调**：码左、图右（实测 D） |

要点：`\tkzexamplewidth` 是“**预算**”而不是“实测宽度”；实测宽度来自 `\wd\tkzexamplebox`。所以 `width=6cm` 的真实含义是“给图 6cm，超了就改成上下排”。

### 4.4 双遍机制：为什么注释既被删掉又能显示

- 注释在捕获时是 **active 的 `%`**（L405）。
- 执行前调用 `\commenthandler`（L412）→ `%` 变成“吞到行末”的宏 → 注释从 `\code@temp` 里消失。
- 排版前调用 `\typesetcomment`（L198/L254/L311）→ `%` 变成“印出斜体红绿”的宏 → 注释显示出来。
- 两件事发生在**不同时刻**，用的是**同一批 token**，所以互不干扰。这是 PGF 手册的经典设计。

### 4.5 `colorbox` vs `mdframed`

| | `\tkz@code`（配 `\tkz@frameset`） | `\tkz@codesplit(ltt)`（自带 mdframed） |
|---|---|---|
| 用途 | 与图并排时的代码栏 | 整宽单排（`code only`、`tkzltxexample`） |
| 底色 | `codebackground` | `codeonlybackground` |
| 边框 | 默认无（`\colorbox`），可用 `frame code=` 加 | `linewidth` 控制 |
| 内外边距 | 无 | 可设 `leftmargin/rightmargin/inner*margin` |
| 文字色 | `textcodecolor`（绿） | `\tkz@codesplit` 绿 / `\tkz@codesplitt` 红 |

---

## 五、键值速查表

### `tkzexample`

| 键 | 参数示例 | 作用 | 定义行 |
|---|---|---|---|
| `execute code=true/false` | `execute code=false` | 是否执行代码 | L104 |
| `code only` | — | 只排代码（= `execute code=false`） | L107 |
| `show num` | — | 显示行号（不重置计数） | L105 |
| `num` | — | 显示行号并**从 1 开始** | L112 |
| `global num` | — | 显示行号并**接着上段** | L115 |
| `width=<长度>` | `width=5.5cm` | 图形栏**宽度预算**（中文注释“图片占用宽度”） | L108 |
| `latex=<长度>` | `latex=6cm` | 宽度预算 + 图装进同宽 minipage（最常用） | L134 |
| `code=<颜色>` | `code=red!20` | 代码区底色 | L109 |
| `graphic=<颜色>` | `graphic=blue!20` | 图形区底色 | L110 |
| `frame code=<颜色>` | `frame code=gray` | 代码框加边框 | L127 |
| `frame tex=<颜色>` | — | 图形框加边框 | L128 |
| `overhang` | — | 码左图右（**不能带值**） | L111 |
| `numcolor=<颜色>` / `numbkgcolor=<颜色>` | — | 行号字色 / 底色 | L113/L114 |
| `normal` / `small` / `very  small` | `small` | 代码字号 | L117–L119 |
| `code style=<字体>` | `code style=\ttfamily\scriptsize` | 整体替换代码字体 | L116 |
| `hsep=<长度>` | `hsep=2pt` | 码与图水平间距 | L131 |
| `above skip` / `below skip` | — | 上下间距（`above` 实际未生效，见 L400） | L129/L130 |
| `pre` / `post` | — | 执行前 / 后插入的代码 | L132/L133 |
| `vbox` | — | 用 `\vbox` 排版执行结果 | L137 |
| 边距类 | `left margin=1em` … | mdframed 内外边距 | L120–L125 |

### `tkzltxexample`

| 键 | 参数示例 | 作用 | 备注 |
|---|---|---|---|
| `small` / `normal` / `very  small` | `small` | 字号 | 有效 |
| `num` / `global num` / `show num` | `num` | 行号 | 有效 |
| `numcolor` / `numbkgcolor` | — | 行号配色 | 有效 |
| `leave comments` | — | 注释当普通文字排出 | 有效（L480–L482 + L518） |
| `ignorespaces` | — | 删注释并忽略留下的空格 | 有效（L478） |
| `code=<颜色>` | — | 代码框底色（改 `codeonlybackground`） | 有效 |
| `line frame width=<长度>` | — | 框线宽 | 有效 |
| 边距类 | — | mdframed 边距 | 有效 |
| `width=<长度>` | — | **无效**（值从未被读取） | L458 |
| `hsep` | — | **无效**（布局不用） | L475 |
| `frame code` / `vbox` | — | **无效**（不经过 `\tkz@frameset`/`\code@preadd`） | L477/L484 |
| `typeset listing={...}` | — | 直接执行花括号内容（通用钩子） | L476 |

---

## 六、实际用法示例

### 6.1 本工程里的真实写法

`TKZdoc-euclide-main.tex` 第 75 行加载（**未加 `saved`**，走 L386–L455 分支）：

```latex
\usepackage{tkzexample-euclide} %代码与图像示例
```

各章节文件里的典型用法（摘自 `TKZdoc-euclide-points.tex`）：

```latex
% 只显示代码，不画图
\begin{tkzexample}[code only,small]
\begin{tikzpicture}[scale=1]
  \tkzInit[xmax=5,ymax=5] % necessary to limit
  ...
\end{tkzexample}

% 图 + 码并排，图宽 6cm，代码小号
\begin{tkzexample}[latex=6cm,small]
\begin{tikzpicture}[scale=0.8]
  \tkzDefPoint(0,0){A}
  ...
\end{tkzexample}

% 只展示 LaTeX 写法（红色代码块，不执行）
\begin{tkzltxexample}[]
  \tikzset{point style/.style = {%
           draw         = black,
           inner sep    = 0pt,
           shape        = circle,
  ...
\end{tkzltxexample}

% 带行号（工程模板里把 num 注释掉，按需打开）
\begin{tkzexample}[
    small,%代码文字大小
    % num,%代码前加行号
    % code=red!20,%代码背景色
    % width=5.5cm,%图片占用宽度
    % graphic=blue!20,%图片背景色
  ]
```

### 6.2 常用组合速记

```latex
\begin{tkzexample}[latex=6cm,small]        % 并排：图 6cm + 小号代码
\begin{tkzexample}[code only,small]        % 整宽代码，无图
\begin{tkzexample}[latex=6cm,small,num]    % 加行号
\begin{tkzexample}[latex=6cm,small,code=gray!10,graphic=blue!5]  % 分区着色
\begin{tkzexample}[code only,small,leave comments] % 注释原样显示（tkzltxexample 用）
```

### 6.3 换配色 / 换字体的正确位置

| 想改什么 | 改哪里 |
|---|---|
| 代码文字颜色（`tkzexample`） | L35 `textcodecolor` |
| 代码文字颜色（`tkzltxexample`） | L36 `textcodecolors` |
| 代码/图形底色 | L32 / L31 |
| 整宽代码框底色 | L33 `codeonlybackground` |
| 行号颜色/底色 | L37 / L34 |
| 代码默认字体 | L39 `\code@style` |
| 图形默认宽度预算 | L143 `every tkzexample/.style={width=6cm}` |

---

## 七、阅读与维护时值得注意的点

以下 9 条均已通过源码逻辑核对（其中 1、2、7 条另做了编译实测）：

| # | 位置 | 现象 | 建议 |
|---|---|---|---|
| 1 | L106 + L111 | `overhang/.is if` 被后面的 `overhang/.code` 覆盖，**不能写 `overhang=false`** | 删除 L106，或加 `.default=true` |
| 2 | L379 + L443（及 L373 的注释“pas clair”） | **`code only` + `overhang` 什么都不输出**（两处条件互斥，都不排代码） | 用 `code only` 时不要加 `overhang`；要修就改成“未执行则排代码” |
| 3 | L328–L330 vs L541–L542 | 同名宏 `\tkz@File@Saved@Name` 被重复定义，**前一处成死代码**；`\tkzref` 无人引用 | 可删 L328–L330 |
| 4 | L92 / L67–L76 / L496 / L390+L376+L439+L523 | `\fileexample`、`\returntospace`、`\tkzltxexamplebox`、`\code@end` **声明后从未使用** | 可删（不影响编译） |
| 5 | L490 + L492 | `\code@post` 被连续定义两次 | 删其一 |
| 6 | L119 / L467 | 键名 `very  small`（**两个空格**），写成 `very small` 可能匹配不上 | 统一改成一个空格 |
| 7 | L328–L330 的命名规则 | 文件名只含“节-小节-小小节”，**同一小节多个示例会互相覆盖** | saved 模式下“一小节一示例”，或用 `\tkzSavedCode[prefix=...]` |
| 8 | L126、L474 | `\tkz@linewidth`、`\tkz@leftmargin` 等都是**普通宏**（未 `\newdimen`），必须先被默认键赋值 | 勿在未走键默认值的路径下直接用 `\tkz@codesplit`，否则 mdframed 拿到空长度会报错 |
| 9 | L178/L234/L291/L312 | 行号状态机**复制了 4 份** | 改行号逻辑必须四处同步；长期维护建议合并成一个内部宏 |

另外两条**设计特点**（不是 bug，但需要知道）：

- **示例体内不要依赖“空行断段”**：`saved` 分支把文件 `\input` 进 `\hbox`（L352），空行的影响与普通分支（`^^M` 设 9，L414）不同。实测两个分支都不报错，但排版表现可能不一致——跨模式搬示例时注意核对。
- **`\tkz@result` 只能调用一次**：`\box\tkzexamplebox` 是“取用”，第二次调用时盒子已空（L158）。

---

## 八、实测验证记录

环境：TeX Live 2026（`C:\texlive\2026\bin\windows\xelatex.exe`），`\documentclass{article}` + `tikz`。

| 编号 | 测试内容 | 结果 |
|---|---|---|
| 基础 | `\usepackage{tkzexample-euclide}` + 一个 `[latex=6cm,small]` 示例 | 编译通过，输出 1 页 |
| 探查 A | `.sty` 内 ``\catcode`\@`` 的值 | **11**（字母），故 L39 的 `\code@style` 定义正确、L40 `\makeatletter` 属保险写法 |
| 探查 B | `\meaning\code` / `\meaning\code@style` | `\code` 未定义；`\code@style` = `macro:->\small \ttfamily`（证明确实定义成功） |
| A | 默认 `[latex=4cm,small]` | 图在左、代码在右（墨绿），符合 L371/L381 顺序 |
| B | `[latex=4cm,small,num]` | 行号 1、2、3 悬于左侧（`\llap`），编号从 1 起 |
| C | `[code only,small]` | 仅整宽代码框（mdframed），无图 |
| D | `[latex=4cm,small,overhang]` | 顺序对调：代码在左、图在右 |
| E | `[small]` 的 `tkzltxexample` | 代码为**酒红**（`textcodecolors`），证实 L525 → L279 链路 |
| F | `[code only,small,overhang]` | **不输出任何内容**（证实第七节第 2 条） |
| G | `[latex=12cm,small]`（图宽 12cm > 预算 6cm） | 改为**上下堆叠**：图在上、码在下（L420/L421） |
| H | `[code only,small,num]` | 行号 1、2 正常（`\tkz@codesplit` 行号路径可用） |
| saved | `\usepackage[saved]{...}` + 两个示例 | 编译通过，生成 `tkzFile-0-0-0.tex`；**两个示例共用同一文件名**（后者覆盖前者，59 字节），证实第七节第 7 条 |

---

### 附：一句话记住这个宏包

> **“先用 `\dospecials` 把源码变成一串死字用于显示，再用 `\endgroup` + `\scantokens` 把它变回活代码用于执行；`\llap` 挂行号，`\hfill`/`\par` 决定左右还是上下。”**

---
# colorbox 与fcolorbox均来自宏包xcolor,定义如下：
```latex
\colorbox{<color>}{<text>}
\fcolorbox{<frame color>}{<background color>}{<text>}
```
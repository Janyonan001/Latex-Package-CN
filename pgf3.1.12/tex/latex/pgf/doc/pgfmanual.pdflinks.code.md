# pgfmanual.pdflinks.code.tex 代码分析

> **文件位置**：`F:\pgf\tex\latex\pgf\doc\pgfmanual.pdflinks.code.tex`（共 416 行）
> **作者**：Christian Feuersänger（pgfplots 作者，PGF 手册维护者之一）
> **许可**：GPL v3
> **功能定位**：为 PGF/TikZ 手册的 `codeexample` 环境自动生成 **PDF 交叉引用（超链接）** 的机制。它让手册中的代码示例（如 `\begin{tikzpicture}[...]`）自动链接到对应命令/键的定义处，无需任何人工输入。

---

## 一、整体作用概述

这个文件是手册编译链路的"超链接引擎"。核心思路：

1. 手册中每个**键、控制序列、环境、词**都事先通过 `\pgfmanualpdflabel` 注册一个"标签"（label），并把标签写入 `.aux` 文件、在 PDF 中生成锚点（`hypertarget`）。
2. 当 `codeexample` 中的代码被排版（pretty-print）时，遇到这些名称就通过 `\pgfmanualpdfref` 自动生成 `\hyperlink` 链接，指向该名称的定义位置。
3. 它还接管了手册中的活动竖线语法 `|....|`：`|...|` 里的内容自动排版并尝试生成交叉引用。

整个系统由若干 `pgfkeys` 键配置驱动，允许在手册前言中开启/关闭、调整前缀搜索列表等。

---

## 二、分段代码解析

### 1. 头部注释（第 1–25 行）

```tex
%--------------------------------------------
%
% Package pgfplots
%
% Provides a user-friendly interface to create function plots (normal
% plots, semi-logplots and double-logplots).
%
% It is based on Till Tantau's PGF package.
%
% Copyright 2007/2008/2019 by Christian Feuersänger.
%
% This program is free software: you can redistribute it and/or modify
% it under the terms of the GNU General Public License as published by
% the Free Software Foundation, either version 3 of the License, or
% (at your option) any later version.
%
% This program is distributed in the hope that it will be useful,
% but WITHOUT ANY WARRANTY; without even the implied warranty of
% MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
% GNU General Public License for more details.
%
% You should have received a copy of the GNU General Public License
% along with this program.  If not, see <http://www.gnu.org/licenses/>.
%
%--------------------------------------------
```

**作用**：标准版权头。说明本文件属于 pgfplots 项目的代码（作者 Christian Feuersänger），基于 Till Tantau 的 PGF 宏包，按 GPL v3 许可分发。这解释了为什么手册源码树里会有这份"外来"代码——它是被借用来给手册生成超链接的工具。

---

### 2. 功能说明注释（第 27–49 行）

```tex
% This file provides an interface to the
% pgfmanual.prettyprint.code.tex thing -- it allows to
%  *generate pdf crossrefs inside of codeexamples automatically*
% without any user input.
%
% Thus, you write
% \begin{codeexample}[]
% \begin{tikzpicture}[options]
% \end{tikzpicture}
% \end{codeexample}
% and pdf cross references to the definitions of 'tikzpicture'
% and any options will be generated automatically.
%
% Furthermore, pdf cross references will be generated for everything
% within vertical bars, |....|.
%
%
%
%
%
% The only necessary thing is that \pgfmanualpdflabel has been called
% for every (fully qualified) key, control sequence, environment or
% whatever.
```

**作用**：文档化的设计说明。要点：

- 本文件与 `pgfmanual.prettyprint.code.tex` 配合：后者负责把代码"美化排版"，前者在其上叠加"自动交叉引用"。
- 示例效果：手册中写 `\begin{codeexample}[] \begin{tikzpicture}[options] ... \end{tikzpicture} \end{codeexample}`，输出时 `tikzpicture` 环境名和 `options` 里的每个键都会自动链接到它们的定义章节。
- `|....|` 竖线语法内的内容同样自动生成交叉引用。
- **唯一前提**：每个（完全限定的）键、控制序列、环境都调用过 `\pgfmanualpdflabel` 注册。

---

### 3. 两个开关宏（第 51–54 行）

```tex
\newif\ifpgfmanualpdfwarnings
\pgfmanualpdfwarningstrue

\newif\ifpgfmanualshowlabels
```

**作用**：定义两个条件开关：

- `\ifpgfmanualpdfwarnings`：自动链接**失败时是否输出警告**（例如引用了不存在的标签），默认**开启**。
- `\ifpgfmanualshowlabels`：是否**显示自动生成的标签**（在页边打印出红色小标签），默认**关闭**；调试前缀搜索是否生效时很有用。

---

### 4. autolinks 样式：codeexample 内代码的逐类链接规则（第 56–77 行）

```tex
\pgfkeys{%
    /codeexample/prettyprint/cs arguments/pgfkeys/.initial=1,
    /codeexample/prettyprint/cs/pgfkeys/.code 2 args={\pgfmanualpdfref{#1}{#1}\{\pgfmanualprettyprintpgfkeys{#2}\pgfmanualclosebrace},
    %
    /codeexample/prettyprint/autolinks/.style={%
        /codeexample/prettyprint/key name/.code={\pgfmanualpdfref{##1}{##1}},
        /codeexample/prettyprint/key name with handler/.code 2 args={\pgfmanualpdfref{##1}{##1}/\pgfmanualpdfref{/handlers/##2}{##2}},
        /codeexample/prettyprint/key value display only/.code={\pgfmanualprettyprintcode{##1}},
        /codeexample/prettyprint/cs/.code={\pgfmanualpdfref{##1}{##1}},
        /codeexample/prettyprint/cs with args/.code 2 args={\pgfmanualpdfref{##1}{##1}\{\pgfmanualprettyprintcode{##2}\pgfmanualclosebrace},
        /codeexample/prettyprint/cs arguments/pgfkeys/.initial=1,
        /codeexample/prettyprint/cs/pgfkeys/.code 2 args={\pgfmanualpdfref{##1}{##1}\{\pgfmanualprettyprintpgfkeys{##2}\pgfmanualclosebrace},
        /codeexample/prettyprint/cs arguments/begin/.initial=1,
        /codeexample/prettyprint/cs/begin/.code 2 args={##1\{\pgfmanualpdfref{##2}{##2}\pgfmanualclosebrace},
        /codeexample/prettyprint/cs arguments/end/.initial=1,
        /codeexample/prettyprint/cs/end/.code 2 args={##1\{\pgfmanualpdfref{##2}{##2}\pgfmanualclosebrace},
        /codeexample/prettyprint/word/.code={\begingroup\pgfkeyssetvalue{/pdflinks/search key prefixes in}{}\pgfmanualpdfref{##1}{##1}\endgroup},
        /codeexample/prettyprint/point/.code={##1},%
        /codeexample/prettyprint/point with cs/.code 2 args={(\pgfmanualpdfref{##1}{##1}:##2},%
    },%
    /codeexample/prettyprint/autolinks,
}%
```

**作用**：注册一组 `/codeexample/prettyprint/...` 键，定义美化排版器遇到各类 token 时如何渲染 + 链接。注意 `.style` 里用 `##1`（样式展开时变成 `#1`）。逐个说明：

| 键 | 触发场景 | 行为 |
|---|---|---|
| `cs arguments/pgfkeys/.initial=1` | `\pgfkeys` 命令的参数个数声明 | 告诉排版器 `\pgfkeys` 有 1 个花括号参数 |
| `cs/pgfkeys/.code 2 args` | 遇到 `\pgfkeys{...}` | 命令名 `#1` 生成引用，参数 `#2` 交给 `\pgfmanualprettyprintpgfkeys` 特殊排版（键值列表），最后输出 `\pgfmanualclosebrace`（右花括号） |
| `key name` | 遇到键名 | 整个键名 `#1` 生成 PDF 引用 |
| `key name with handler` | 键名带处理器（如 `/tikz/x/.cd` 风格） | 键名引用 + `/handlers/` + 处理器名引用（处理器也有自己的定义章节） |
| `key value display only` | 只显示键值 | 键值仅用 `\pgfmanualprettyprintcode` 排版，**不**生成链接 |
| `cs` | 普通控制序列 | `\foo` → 引用 |
| `cs with args` | 带参数的控制序列 | 命令名引用，参数排版后加 `\pgfmanualclosebrace` |
| `cs arguments/begin` / `cs/begin` | `\begin{env}` | 命令名原样输出 + `{` + 环境名 `#2` 生成引用 + `}` |
| `cs arguments/end` / `cs/end` | `\end{env}` | 同上（环境名引用） |
| `word` | 普通词 | 临时清空前缀搜索列表（该词不限定前缀），然后生成引用 |
| `point` | 坐标点（如 `(1,2)`） | 原样输出，不链接 |
| `point with cs` | 带控制序列的点（如 `(30:1cm)` 的 `30` 来自宏） | `(` + 控制序列引用 + `:` + 其余 + `}` |

最后一行 `/codeexample/prettyprint/autolinks` 表示**立即应用**该样式（触发样式中的所有 `.code` 注册）。

---

### 5. `/pdflinks/...` 全局配置键（第 79–127 行）

```tex
\pgfkeys{
    %
    % Enables or disables the parsing of codeexamples.
    /pdflinks/codeexample links/.is if=pgfmanualprettyenabled,
    /pdflinks/codeexample links/.default=true,
    %
    % How to render a hyperlink
    /pdflinks/render hyperlink/.code={#1},
    %
    % whenever an unqualified key is found, the following key prefix
    % list is tried to find a match.
    /pdflinks/search key prefixes in/.initial={/tikz/,/pgf/},
    %
    % Enables or disables warnings for failed auto links:
    /pdflinks/warnings/.is if=pgfmanualpdfwarnings,
    /pdflinks/warnings/.default=true,
    %
    % Shows the autogenerated labels. This is useful to check if the
    % 'search key prefixes in' worked as it ought to.
    /pdflinks/show labels/.is if=pgfmanualshowlabels,
    /pdflinks/show labels/.default=true,
    /pdflinks/show labels=false,
    % will be invoked with '#1' set to the generated label.
    /pdflinks/show labels code/.code={
        \hbox to 0pt{%
            \vbox to 0pt{\hsize=0pt
                \vskip-\baselineskip
                \hbox to \hsize{%
                    \hss
                    {\footnotesize\ttfamily\textcolor{red}{#1}}%
                    \hss
                }%
                \vss
            }%
            \vbox to 0pt{\hsize=0pt
                \vss
                \hbox to \hsize{%
                    \hss
                    {\footnotesize\ttfamily\textcolor{red}{$\vert$}}%
                    \hss
                }%
            }%
            \vsize=0pt
        }%
    },
    %
    % the link prefix written to the pdf file:
    /pdflinks/internal link prefix/.initial=pgf,
}
```

**作用**：注册全局配置键，均挂在 `/pdflinks/` 命名空间下：

- `/pdflinks/codeexample links`：总开关（`\ifpgfmanualprettyenabled`），是否解析 codeexample 生成链接；默认 `true`。
- `/pdflinks/render hyperlink`：定义"链接文本如何渲染"，默认 `{#1}` 即原样输出（可重定义为彩色等）。
- `/pdflinks/search key prefixes in`：遇到**未限定前缀的键名**时依次尝试的前缀列表，默认 `/tikz/,/pgf/`。
- `/pdflinks/warnings`：失败链接的警告开关（对应 `\ifpgfmanualpdfwarnings`），默认开。
- `/pdflinks/show labels`：调试开关——把自动生成的标签以红色小字打印在页边；默认**关**。
- `/pdflinks/show labels code`：显示标签的具体排版代码。它构造一个**零尺寸盒子**（`\hbox to 0pt`/`\vbox to 0pt`，宽高均为 0），在页面当前行上边界位置用红色小号等宽字体打印标签文本和一个竖线 `|`，不影响正文布局（`\vsize=0pt` 也让该盒子不占版心高度）。
- `/pdflinks/internal link prefix`：写入 PDF 的链接名前缀，默认 `pgf`（最终目标名形如 `pgf.<label>`，避免与其他宏包的 hyperref 目标冲突）。

---

### 6. catcode 准备工作（第 129–133 行）

```tex
\begingroup
    \catcode`\_=12
    \gdef\pgfmanualpdf@underscore{_}%
    \catcode`\ =13\relax\gdef\pgfmanualpdf@install@active@space{\def {\space}}%
\endgroup
```

**作用**：在临时组里改变 catcode 后定义两个全局辅助宏，供后续使用：

- `\catcode`\_`=12`：把下划线临时变成"其他字符"，于是 `\gdef\pgfmanualpdf@underscore{_}` 能安全地存下一个"普通下划线字符"（标签中需要用到字面下划线时用它）。
- `\catcode`\ =13`：把空格临时变成活动字符（active），此时 `\def {\space}` 可行——`\pgfmanualpdf@install@active@space` 被定义为"把活动空格重新定义为普通空格"。

（组结束时 catcode 恢复原状，但两个全局宏保留。）

---

### 7. 特殊 token 替换表 `\pgfmanualpdf@installreplacements`（第 135–154 行）

```tex
\gdef\pgfmanualpdf@installreplacements{%
    \def\marg##1{{##1}}%
    \def\oarg##1{[##1]}%
    \def\meta##1{meta(##1)}%
    \def\x{x}%
    \def\textbackslash{back/}%
    \def\\{\textbackslash}%
    \def\space{:}%
    \edef\ {\space}%
    \edef\SPACE{\` \relax}%
    \ifnum\the\catcode`\ =13 %
        \pgfmanualpdf@install@active@space
    \fi
    \edef\#{}%
    \def\printanat{@}%
    \def\protect{}%
    \def\textasciicircum{o}%
        \def\_{\pgfmanualpdf@underscore}%
    \expandafter\edef\pgfmanual@verb@activebar{\pgfmanual@verb@bar}%
}%
```

**作用**：在"处理标签文本"的局部上下文中安装一组替换宏，把标签里可能出现的、**写进 PDF 目标名时会出问题**的 token 全部换成安全表示（因为 PDF 链接目标名只允许可打印 ASCII 字符，反斜杠、花括号、`#` 等都会导致 `hyperref` 出错）：

| 原 token | 替换为 | 原因 |
|---|---|---|
| `\marg{...}` | `{...}`（去掉 `\marg` 包装） | `\marg` 是手册的"必选参数"标记宏 |
| `\oarg{...}` | `[...]` | `\oarg` 是"可选参数"标记宏 |
| `\meta{...}` | `meta(...)` | `\meta` 是"元信息"标记宏（如参数描述） |
| `\x` | `x` | pgfplots 泛型样式中的迭代变量 |
| `\textbackslash` | `back/` | 反斜杠不能出现在目标名中 |
| `\\` | `\textbackslash`（再变 `back/`） | 双反斜杠同样 |
| `\space` | `:` | 空格不能出现在目标名中，用冒号占位 |
| 活动空格 | `\space`（即 `:`） | 同上 |
| `\#` | 空 | `#` 在目标名/aux 中危险，直接丢弃 |
| `\printanat` | `@` | 提供 `@` 的可打印写法 |
| `\protect` | 空 | 去除 LaTeX 保护标记 |
| `\textasciicircum` | `o` | `^` 危险，近似替代 |
| `\_` | `_`（普通下划线） | 下划线在目标名中安全 |
| 活动竖线 | 普通竖线 | 标签内容统一为普通 `|` |

这些替换让最终目标名只包含安全字符，保证 `hyperref` 的 `\hypertarget`/`\hyperlink` 正常工作。

---

### 8. `\pgfmanualpdflabel`：注册交叉引用标签（第 156–191 行）

```tex
% Defines a new pdf cross ref label for use with \pgfmanualpdfref.
%
% Usage:
%     \pgfmanualpdflabel{<label>}{<text>}
% #1: the label.
% The text #2 will be shown in the resulting pdf (if it is not empty).
%
% There is also support for catcode changes if <label> contains
% something which shouldn't be written as-is into .aux files:
%     \pgfmanualpdflabel[\catcode`\|=12 ]{|-}{}
% -> this will write
% \begingroup \catcode `\|=12
%     <code to deal with the label |-  >
% \endgroup
% into the .aux file.
%
\def\pgfmanualpdflabel{\pgfutil@ifnextchar[{\pgfmanualpdflabel@opt}{\pgfmanualpdflabel@opt[]}}%
\def\pgfmanualpdflabel@opt[#1]#2#3{%
    \begingroup
    %
    \def\pgfmanualpdf@catcode{#1}%
    \pgfmanualpdf@catcode
    %
    \pgfmanualpdflabel@generate{#2}{#3}%
    %
    % this is pgfplots-specific: pgfplots supports generic styles which
    % contain '\x' where '\x' iterates through 'x,y,z'.
    \pgfutil@in@\x{#2}%
    \ifpgfutil@in@
        \def\x{y}%
        \pgfmanualpdflabel@generate{#2}{#3}%
        \def\x{z}%
        \pgfmanualpdflabel@generate{#2}{#3}%
    \fi
    \endgroup
}%
```

**作用**：定义**标签注册命令** `\pgfmanualpdflabel{label}{text}`：

- 支持可选参数 `[catcode 设置]`：若标签里有特殊字符（如 `|-`），无法原样写入 `.aux` 文件，可选参数给出恢复 catcode 的代码。实现为：把可选参数存为 `\pgfmanualpdf@catcode` 并**当场执行**（改变 catcode 后再解析 `#2`），写 aux 时会用 `\begingroup <catcode代码> ... \endgroup` 包裹（见下一块）。
- 核心调用 `\pgfmanualpdflabel@generate{#2}{#3}`。
- **pgfplots 特例**：如果标签文本里含 `\x`（pgfplots 泛型样式以 `\x` 遍历 x/y/z 轴），则自动再为 `y`、`z` 两个变体各注册一次，保证三个轴的样式都能命中链接。

---

### 9. `\pgfmanualpdflabel@generate`：标签生成的真正实现（第 192–241 行）

```tex
\def\pgfmanualpdflabel@generate#1#2{%
    \pgfmanual@handlespeciallabeltokens@in{#1}%
    %
    \def\pgfmanualpdflabel@generateone{0}%
    \pgfutil@ifundefined{pgfd@lbl@\pgfmanualpdflabel@@}{%
        % ok, no such label is known.
        \def\pgfmanualpdflabel@generateone{1}%
    }{%
        \if\csname pgfd@lbl@\pgfmanualpdflabel@@\endcsname a% "a"ux
            % ah, it is "just" known from a previous run, but there is
            % no code in the pdf! Write it!
            \def\pgfmanualpdflabel@generateone{1}%
        \else
            % ok, we already wrote one before. Skip.
        \fi
    }%
    \if\pgfmanualpdflabel@generateone1%
        \ifpgfmanualshowlabels
            \pgfkeysvalueof{/pdflinks/show labels code/.@cmd}{\pgfmanualpdflabel@@}\pgfeov
        \fi
        %
        \if@filesw
        \ifx\pgfmanualpdf@catcode\pgfutil@empty
        \else
            \toks0=\expandafter{\pgfmanualpdf@catcode}%
            \immediate\write\@auxout{%
                \noexpand\begingroup
                \the\toks0
            }%
        \fi
        \immediate\write\@auxout{%
            \noexpand\expandafter\noexpand\gdef
            \noexpand\csname pgfd@lbl@\pgfmanualpdflabel@@\noexpand\endcsname{a}% a = known in "a"ux file
        }%
        \ifx\pgfmanualpdf@catcode\pgfutil@empty
        \else
            \immediate\write\@auxout{\noexpand\endgroup}%
        \fi
        \fi
        \expandafter\gdef\csname pgfd@lbl@\pgfmanualpdflabel@@\endcsname{w}% 1. remember the label AND remember that we "w"rote it into the pdf.
        \edef\pgfmanualpdflabel@@{\pgfkeysvalueof{/pdflinks/internal link prefix}.\pgfmanualpdflabel@@}%
        \ifvmode%
          \expandafter\hypertarget\expandafter{\pgfmanualpdflabel@@}{#2}%
        \else%
          {\setbox0=\hbox{\raise1em\hbox{\expandafter\hypertarget\expandafter{\pgfmanualpdflabel@@}{}}}\ht0=0pt\box0}#2%
        \fi%
    \else
        #2%
    \fi
}%
```

**作用**：核心生成逻辑，三步走：

1. **去重判断**：先处理特殊 token 得到规范化标签 `\pgfmanualpdflabel@@`。查宏 `pgfd@lbl@<label>`：
   - 完全未定义 → 需要生成（置 1）；
   - 值为 `a`（只存在于 `.aux`，是上一轮编译记下的、但本 PDF 还没生成锚点）→ 需要生成；
   - 值为 `w`（本 PDF 已写入）→ 跳过，避免重复锚点。
2. **需要生成时**：
   - 若开启了 `show labels`，在页面边界打印红色标签（调试）。
   - 若 `\if@filesw` 且提供了 catcode 代码，向 `.aux` 写入 `\begingroup <catcode> \gdef\csname pgfd@lbl@<label>\endcsname{a} \endgroup`——即"告诉下一轮编译：这个标签存在"。用 `a`（aux）标记。
   - 在内存中 `\gdef pgfd@lbl@<label>{w}`（w = written into pdf）。
   - 给标签加内部前缀 `pgf.`（`/pdflinks/internal link prefix`）后生成锚点：**垂直模式**（两段落之间）直接用 `\hypertarget{目标名}{#2}` 把 `#2` 文本作为锚点内容；**水平模式**（行内）先构造一个零高度盒子（`\raise1em` 把锚点抬高 1em，`\ht0=0pt` 使盒子不占高度）放锚点，再输出 `#2`，这样行内锚点不破坏行距。
3. **已存在时**：直接输出 `#2`（不重复生成锚点）。

---

### 10. `\pgfmanualpdfref`：生成对某标签的引用（第 243–280 行）

```tex
% A pdf reference to label `#1' with (TeX) text `#2'.
% @see also \verbpdfref.
\def\pgfmanualpdfref#1#2{%
    \begingroup
    \pgfmanual@handlespeciallabeltokens@in{#1}%
    %
    \ifcsname pgfd@lbl@\pgfmanualpdflabel@@\endcsname
    \else
        \global\let\pgfmanual@glob=\pgfmanualpdflabel@@
        \def\pgfmanual@tempa{\foreach \prefix in }%
        \pgfkeysgetvalue{/pdflinks/search key prefixes in}\pgfmanual@tempb
        \expandafter\pgfmanual@tempa\expandafter{\pgfmanual@tempb}{%
            \edef\pgfmanualpdflabel@@{\prefix\pgfmanualpdflabel@@}%
            \expandafter\pgfmanual@handlespeciallabeltokens@in\expandafter{\pgfmanualpdflabel@@}%
            \ifcsname pgfd@lbl@\pgfmanualpdflabel@@\endcsname
                \xdef\pgfmanual@glob{\pgfmanualpdflabel@@}%
                \breakforeach
            \fi
        }%
        \let\pgfmanualpdflabel@@=\pgfmanual@glob
        \ifcsname pgfd@lbl@\pgfmanualpdflabel@@\endcsname
        \else
            \ifpgfmanualpdfwarnings
                \begingroup
                    \toks0={#1}%
                    \pgfmanual@warning{pgfmanualpdfref{\the\toks0 }: target label does not exist.}%
                \endgroup
            \fi
            #2%
            \let\pgfmanualpdflabel@@=\pgfutil@empty
        \fi
    \fi
    \ifx\pgfmanualpdflabel@@\pgfutil@empty
    \else
        \expandafter\pgfmanualpdfref@\expandafter{\pgfmanualpdflabel@@}{#2}%
    \fi
    \endgroup
}%
```

**作用**：`\pgfmanualpdfref{label}{text}` —— 对标签 `label` 生成引用，链接文本为 `text`。逻辑：

1. 规范化标签 token。
2. 若标签**直接存在**（`pgfd@lbl@...` 已定义）→ 跳到第 5 步直接引用。
3. 若不存在 → **尝试前缀搜索**：用 `\foreach` 遍历 `/pdflinks/search key prefixes in` 列表（如 `/tikz/`、`/pgf/`），每次把前缀加到标签前再查一次；命中即记录并 `\breakforeach` 停止。这样手册里写未限定键名（如 `line width`）也能链接到 `/tikz/line width` 的定义。
4. 前缀搜索仍失败 → 若开警告则输出 `pgfmanualpdfref{...}: target label does not exist.`（用 `\pgfmanual@warning`）；只输出文本 `#2`（无链接），并把标签清空。
5. 标签有效 → 调 `\pgfmanualpdfref@` 实际输出链接。

---

### 11. `\pgfmanualpdfref@`：实际输出超链接（第 281–287 行）

```tex
\def\pgfmanualpdfref@#1#2{%
    \pgfkeysgetvalue{/pdflinks/internal link prefix}\pgfmanual@temp
    \expandafter\hyperlink\expandafter{\pgfmanual@temp.#1}{\pgfkeysvalueof{/pdflinks/render hyperlink/.@cmd}{#2}\pgfeov}%
    \ifpgfmanualshowlabels
        \pgfkeysvalueof{/pdflinks/show labels code/.@cmd}{#1}\pgfeov
    \fi
}%
```

**作用**：执行实际的 `\hyperlink{<前缀>.<标签>}{<渲染后的文本>}`。链接目标名 = 内部前缀 `pgf.` + 标签（与 `\pgfmanualpdflabel@generate` 里生成的锚点名一致）。链接文本经由 `/pdflinks/render hyperlink` 键渲染（默认原样）。若开了 `show labels`，同时在页边打印标签名（调试）。

---

### 12. 特殊 token 处理 `\pgfmanual@handlespeciallabeltokens@in`（第 289–318 行）

```tex
% Handles special tokens in a pdf label which should be treated with
% care.
%
% For example, backslashes might produce problems.
% This occurs quite frequently with automatically generated hyperrefs
% inside of codeexamples where \pgfmanualpdfref will be invoked -
% there, we get the catcode 12 backslashes.
% Check for them!
%
% #1: a token list which shall be used either as cross ref or as
% label.
%
% On output, the macro \pgfmanualpdflabel@@ will be '\edef'ed to the
% new, possibly modified value.
\def\pgfmanual@handlespeciallabeltokens@in#1{%
    \begingroup
    \pgfmanualpdf@installreplacements
    \expandafter\pgfutil@in@\pgfmanual@pretty@backslash{#1}%
    \ifpgfutil@in@
        % assume the backslash is the first char and substitute it:
        \pgfmanualpdfref@substitute@backslash#1\relax
    \else
        \edef\pgfmanualpdflabel@@{#1}%
    \fi
    \def\pgfmanual@tmp{\pgfutilstrreplace{ }{\space}}%
    \expandafter\pgfmanual@tmp\expandafter{\pgfmanualpdflabel@@}%
    \edef\pgfmanualpdflabel@@{\pgfretval}%
    \pgfmath@smuggleone\pgfmanualpdflabel@@
    \endgroup
}%
```

**作用**：把"用于交叉引用或标签的 token 列表"`#1` 规范化：

- 先安装替换表（第 7 块）。
- 检查是否含反斜杠（`\pgfmanual@pretty@backslash` 是 catcode 12 的反斜杠标记）：有 → 假定反斜杠在开头，调用 `\pgfmanualpdfref@substitute@backslash` 处理；没有 → 直接 `\edef` 展开为标签。
- 再把**空格**替换为 `\space`（冒号占位），因为目标名不允许空格。
- 用 `\pgfmath@smuggleone` 把结果带出 `\begingroup...\endgroup`（因为中间改过 catcode，不能直接结束组）。

注释中特别说明：这种情况在 codeexample 自动生成的 hyperref 中**经常出现**——那里的反斜杠是 catcode 12 的（verbatim 上下文），必须检查替换。

---

### 13. 反斜杠替换 `\pgfmanualpdfref@substitute@backslash`（第 320–322 行）

```tex
\expandafter\def\expandafter\pgfmanualpdfref@substitute@backslash\expandafter#\expandafter1\pgfmanual@pretty@backslash#2\relax{%
    \edef\pgfmanualpdflabel@@{#1\textbackslash #2}%
}%
```

**作用**：把 `#1`（以 catcode 12 反斜杠开头的标签）拆成 `反斜杠之前的部分 #1` + `反斜杠之后的部分 #2`，然后重组为 `#1\textbackslash #2`——用 `\textbackslash` 宏（在替换表中被定义为 `back/`）替换字面反斜杠，使目标名安全。模式匹配利用 `\pgfmanual@pretty@backslash` 作为分隔符，`\relax` 作结尾标记。

---

### 14. `\declareandlabel`：声明并注册标签（第 324–340 行）

```tex
% Typesets '#1' in red,\texttt like every declaration. It will also
% generate a pdf cross ref anchor for #1.
%
% WARNING: this changes catcodes! In case this is not acceptable in
% your context, you will need to generate a \pgfmanualpdflabel
% manually.
%
% \declareandlabel{\controlsequence}  can be used as |\controlsequence|
\def\declareandlabel{%
    \begingroup
    \pgfmanual@verb@preparecatcodes@
    \def\pgfmanualprettyprinterhandlecollectedargs##1{%
        \pgfmanualpdflabel##1{\texttt{\declare##1}}% mark: '##1' contains already braces.
        \endgroup
    }%
    \pgfmanualprettyprintercollectargcount1{\relax}%
}
```

**作用**：用于手册条目头部——`\declareandlabel{\controlsequence}`：

- 先把 catcode 调整为 verb 模式（`\pgfmanual@verb@preparecatcodes@`，这样参数按"原样"读取，反斜杠是 catcode 12）。
- 复用美化排版器的参数收集器 `\pgfmanualprettyprintercollectargcount1` 抓取 1 个花括号参数，回调 `\pgfmanualprettyprinterhandlecollectedargs`。
- 回调里对抓到的内容 `##1` 调用 `\pgfmanualpdflabel##1{\texttt{\declare##1}}`：**注册标签**（标签 = 命令名），并把显示文本排版为 `\texttt{\declare...}`（`\declare` 是手册宏，把命令名渲染成红色等宽字体）。
- 注意 `##1` 已含花括号（收集器返回的），所以 `\pgfmanualpdflabel##1{...}` 相当于 `\pgfmanualpdflabel{\cs}{...}`。
- 警告注释：**会改变 catcode**，若调用环境不允许，需手动 `\pgfmanualpdflabel`。

---

### 15. `\verbpdfref`：verbatim 式引用（第 342–357 行）

```tex
%
% \verbpdfref{\controlsequence more stuff}
% is the same as writing |\controlsequence more stuff|, but the
% *complete* argument is supposed to be one label.
%
% The difference to \pgfmanualpdfref{...}{} is that the argument is
% supposed to be verbatim text.
\def\verbpdfref{%
    \begingroup
    \pgfmanual@verb@preparecatcodes@
    \def\pgfmanualprettyprinterhandlecollectedargs##1{%
        \pgfmanualpdfref##1{\texttt{##1}}% mark: '##1' contains already braces.
        \endgroup
    }%
    \pgfmanualprettyprintercollectargcount1{\relax}%
}
```

**作用**：`\verbpdfref{\controlsequence more stuff}` ≈ 手写 `|\controlsequence more stuff|`，区别是**整个参数作为一个完整标签**，且参数按 verbatim 文本读取（catcode 12）。实现与 `\declareandlabel` 几乎相同，只是把 `\pgfmanualpdflabel` 换成 `\pgfmanualpdfref`（生成**引用**而非注册锚点），显示文本为 `\texttt{##1}`。

---

### 16. 活动竖线 `|...|` 的自动交叉引用（第 359–418 行）

```tex
% Prepare active vertical bars, |....| for auto-pretty cross
% referencing.
%
% Example:
%  |\pgfkeys| -> will generate a hyperref!
{
    \catcode`\|=12
    \gdef\pgfmanual@verb@bar{|}%
%    \gdef\pgfmanual@verb@collect#1|{%
%        % this command will also handle control sequences.
%        \texttt{\pgfmanualprettyprintpgfkeys{#1}}%
%        \endgroup
%    }%
    \catcode`\|=13
    \gdef\pgfmanual@verb@activebar{|}%
}
\def\pgfmanual@verb{%
    \begingroup
    \pgfmanual@verb@preparecatcodes@
    \toksdef\t@pgfmanual@verb=0
    \t@pgfmanual@verb={}%
    \pgfmanual@verb@collect
}
% this version of \pgfmanual@verb@collect is less efficient than the
% one uncommented above. BUT: it can auto-detect the case when
% |...| has been provided somewhere where I can't change catcodes!
% The other one would simply fail to compile.
\def\pgfmanual@verb@collect#1{%
    \def\pgfmanual@temp{#1}%
    \ifx\pgfmanual@temp\pgfmanual@verb@bar
        % ok, finish:
        \edef\pgfmanual@verb@collect@next{%
            % this command will also handle control sequences.
            \noexpand\endgroup
            \noexpand\texttt{\noexpand\pgfmanualprettyprintpgfkeys{\the\t@pgfmanual@verb}}%
        }%
    \else
        \ifx\pgfmanual@temp\pgfmanual@verb@activebar
            % ohoh... that should not happen! It means someone invoked
            % |...| within an argument; I couldn't change catcodes.
            % Ok, resort to a simple fallback solution.
            % FIXME : I have just realized that THIS DOESN'T PRESERVE SPACES
            \edef\pgfmanual@verb@collect@next{%
                \noexpand\endgroup
                \noexpand\texttt{\the\t@pgfmanual@verb}%
            }%
        \else
            \t@pgfmanual@verb=\expandafter{\the\t@pgfmanual@verb #1}%
            \let\pgfmanual@verb@collect@next=\pgfmanual@verb@collect
        \fi
    \fi
    \pgfmanual@verb@collect@next
}%

\AtBeginDocument{%
    \ifpgfmanualprettyenabled
        \catcode`\|=13
        \expandafter\let\pgfmanual@verb@activebar=\pgfmanual@verb
    \fi
}%
```

**作用**：接管手册的 `|....|` 语法（传统上等价于 `\verb` 的简写），使其自动排版并生成交叉引用：

- 定义两个记号：`\pgfmanual@verb@bar` = 普通竖线（catcode 12 下读入）、`\pgfmanual@verb@activebar` = 活动竖线（catcode 13 下读入）。
- `\pgfmanual@verb`：开启收集——设置 verb 的 catcode（特殊字符变 other、`%` 不处理注释、空格/tab 变活动），初始化 token 寄存器 `\t@pgfmanual@verb` 为空，然后逐 token 收集。
- `\pgfmanual@verb@collect`：每次吃掉一个 token `#1`：
  - 若等于**普通竖线**（正常结束）→ 把收集到的内容交给 `\pgfmanualprettyprintpgfkeys` 美化排版（内部会对命令/键生成链接），结束。
  - 若等于**活动竖线**（异常情况：说明 `|...|` 出现在某个无法改变 catcode 的参数上下文里）→ 退化为简单模式：仅 `\texttt{收集内容}`，不加美化链接（注释 FIXME：该退化路径不保留空格）。
  - 否则 → 把 token 追加进寄存器，继续收集。
- `\AtBeginDocument`：若链接功能启用（`\ifpgfmanualprettyenabled`），把活动竖线定义为 `\pgfmanual@verb`——即从文档开始，`|` 变为活动字符，遇到即启动自动收集。这样 `|\pgfkeys|` 就能自动生成超链接。

注释中解释了为什么用"逐 token 收集"版本而非更高效的"以 `|` 为分隔符"版本：后者在无法改变 catcode 的上下文会直接编译失败，前者能自动检测并降级。

---

### 17. verb catcode 准备 `\pgfmanual@verb@preparecatcodes@`（第 420–430 行）

```tex
\def\pgfmanual@verb@preparecatcodes@{%
    \let\do\@makeother%
    \dospecials%
    \catcode`\%=12 % THATS IMPORTANT! Do *not* handle comments!
    % these catcodes are expected by the pretty printer...
    %\catcode`\^^M=13
    \catcode`\ =13
    \catcode`\^^I=13
    \expandafter\def\pgfmanual@pretty@activespace{\space}%
    \expandafter\def\pgfmanual@pretty@activetab{\space\space\space\space}%
}%
```

**作用**：`\dospecials` + `\@makeother` 把所有特殊字符（`\ { } $ & # ^ _ % ~` 等）变为"其他字符"（catcode 12），模拟 `\verb` 的环境。然后：

- **`\catcode`\%`=12**：注释符 `%` 也保持普通字符（**关键**：不处理注释，即 `|...|` 里的 `%` 是字面量）——注释强调"THATS IMPORTANT! Do *not* handle comments!"。
- 空格 `\catcode`\ =13` 和制表符 `\catcode`\^^I=13` 变为**活动字符**：空格定义为 1 个 `\space`，tab 定义为 4 个 `\space`（`\pgfmanual@pretty@activespace` / `\pgfmanual@pretty@activetab`）。这是美化排版器期望的 catcode 状态（它能识别活动空格做缩进）。
- 注释掉的 `\catcode`\^^M=13` 说明原作者曾考虑把换行符也变活动，最终未启用。

---

### 18. 文件结束（第 431–433 行）

```tex
\endinput
% vi: ts=4 sw=4
```

**作用**：`\endinput` 告诉 TeX 忽略其后内容（防止文件被二次读入时执行多余代码）；`vi: ts=4 sw=4` 是编辑器模型行（Vi/Vim 缩进设置）。

---

## 三、文件间关系小结

- **依赖**：`pgfmanual.pdflinks.code.tex` 使用美化排版器 `pgfmanual.prettyprinter.code.tex` 提供的 `\pgfmanualprettyprintcode`、`\pgfmanualprettyprintpgfkeys`、`\pgfmanualprettyprintercollectargcount`、`\pgfmanualprettyprinterhandlecollectedargs`、`\pgfmanualclosebrace` 等命令；使用 PGF 内核的 `\pgfkeys`、`\pgfutil@ifnextchar`、`\pgfutil@in@`、`\pgfmath@smuggleone` 等。
- **被谁使用**：手册宏文件 `pgfmanual-en-macros.tex` 中的条目环境（`\begin{command}{...}`、`\begin{key}{...}` 等）通过 `\pgfmanualpdflabel` 注册锚点；正文中的 `|...|` 与 `codeexample` 输出通过 `\pgfmanualpdfref` 自动成链。
- **与 hyperref 的关系**：锚点用 `\hypertarget`、链接用 `\hyperlink`（hyperref 提供的底层命令），链接目标统一加 `pgf.` 前缀避免命名冲突。

---

*本 md 由代码分析自动生成，原文完整保留于上方各代码块中。*

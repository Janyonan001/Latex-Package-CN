# pgfmanual.prettyprinter.code.tex 代码分析

> **文件位置**：`F:\pgf\tex\latex\pgf\doc\pgfmanual.prettyprinter.code.tex`（共 1089 行）
> **作者**：Christian Feuersänger（pgfplots 作者）
> **许可**：GPL v3
> **功能定位**：PGF 手册 `codeexample` 环境的**代码美化排版器（pretty printer）**。它不是 lstlistings 那样的语法高亮器，而是一个按严格假设工作的 token 级排版引擎：把代码行中的**键名、键值、控制序列、参数、坐标点、注释**识别出来，再交给可配置的钩子（pgfkeys）逐个渲染（例如加链接、加颜色）。

---

## 一、整体作用概述

`pgfmanual.prettyprinter.code.tex` 是 `pgfmanual.pdflinks.code.tex` 的"排版引擎"，两者配合实现 codeexample 的美化输出：

1. 输入约定：代码必须以 **verbatim 方式读取**（所有字符 catcode 11/12，空格/tab/换行 catcode 13 活动）。
2. 主循环逐 token 扫描，识别出结构：
   - `[...]` → 进入 **pgfkeys 键值列表**子解析器；
   - `\command` → 收集控制序列名，按注册的参数个数继续收集花括号参数；
   - `(...)` → 识别为**坐标点**（可带坐标系前缀如 `(30:1cm)`）；
   - 其它 → 按单词收集。
3. 每识别出一类结构，就调用对应的 `/codeexample/prettyprint/...` 键的 `.code`（可被手册宏文件或 pdflinks 覆盖，实现着色、超链接等）。
4. 注释（`%` 起）单独处理：`%` 变为活动字符，注释内容直排（可配置 `comment font`），直到换行结束。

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

**作用**：版权头，同 pdflinks 文件——pgfplots 项目代码，GPL v3。

---

### 2. 功能说明注释（第 27–36 行）

```tex
% this is some kind of "plug-in" for pgfmanual-en-macros.tex which
% provides pretty printing of the code lines in 'codeexample'.
%
% It requires to be invoked with \pgfmanualprettyprintcode{#1} at the
% right place.
%
% ATTENTION:
% this is NOT a sophisticated syntax highlighter like lstlistings!
% It has rather strict assumptions about how to use it (the input must
% have been read verbatim, for example).
```

**作用**：设计说明——它是 `pgfmanual-en-macros.tex` 的"插件"，通过 `\pgfmanualprettyprintcode{#1}` 被调用。**明确警告**：这不是 lstlistings 那种成熟的语法高亮器，使用有严格假设（输入必须是 verbatim 读入的）。

---

### 3. 用户接口 pgfkeys（第 42–234 行）

```tex
% USER INTERFACE
\pgfkeys{%
    % this is the public hook into
    % \begin{codeexample}...\end{codeexample} which triggers pretty
    % printing:
    /codeexample/typeset listing/.code=    {\pgfmanualprettyprintcode{#1}},
    %
    % this key will be invoked whenever a key in key-value context has been identified.
    %
    % It won't be invoked for handled keys like |my style/.style=....|, see below.
    %
    % #1 will be the keys name.
    /codeexample/prettyprint/key name/.code={#1},
    %
    % A variant which will be used instead of |key name| if the key
    % has a key handler. For example, when the pretty printer finds
    % |my style/.style|, it will call
    % |key name with handler={my style}{.style}.
    /codeexample/prettyprint/key name with handler/.code 2 args={#1/#2},
    %
    % Will be invoked whenever the value of a key has been found.
    % It will be invoked AFTER 'key name' and not at all if there was
    % no value.
    %
    % #1: the key's name
    % #2: the key's value.
    %
    % The default implementation checks if there is a special handler
    % for the key name '#1', in
    %    /codeexample/prettyprint/key value/#1.
    % For example:
    %    /codeexample/prettyprint/key value/my key/.code 2 args={name=#1, value =#2}
    % If such a key exists, it will be invoked with {#1}{#2} as
    % arguments. Otherwise, the generic method
    %     /codeexample/prettyprint/key value with style detection={#1}{#2}
    % will be invoked.
    /codeexample/prettyprint/key value/.code 2 args={%
        \pgfkeysifdefined{/codeexample/prettyprint/key value/#1}{%
            \pgfkeysalso{/codeexample/prettyprint/key value/#1={#1}{#2}}%
        }{%
            \pgfkeysalso{/codeexample/prettyprint/key value with style detection={#1}{#2}}%
        }%
    },
    % A helper macro for the default 'key value' implementation.
    /codeexample/prettyprint/key value with style detection/.code 2 args={%
        \pgfutil@in@{style}{#1}%
        \ifpgfutil@in@
            \pgfmanualprettyprintpgfkeys{#2}%
        \else
            \pgfkeysalso{/codeexample/prettyprint/key value display only={#2}}%
        \fi
    },%
    %
    % Will be invoked by the default 'key value' implementation to
    % typeset the value as such.
    /codeexample/prettyprint/key value display only/.code={#1},
    %
    % Used to typeset a single word. A word is something which has not
    % been identified in any other context; a maximal sequence of
    % non-white-space tokens.
    /codeexample/prettyprint/word/.code={#1},
    %
    % A two-argument code key which invokes '#1' if spaces shall
    % delimit words and '#2' if not.
    % This may be useless. Handle with care!
    /codeexample/prettyprint/if space is word delim/.code 2 args={%
        #1%
    },%
    %
    % A three-argument code key which should invoke '#2' if the single
    % token '#1' is a word delimiter and '#3' if that is not the case.
    % Note that '#1' doesn't have the usual catcodes (see the
    % \pgfmanual@pretty@** macros)!
    % Furthermore, white spaces are treated separately.
    /codeexample/prettyprint/if is word delim/.code args={#1#2#3}{%
        \edef\pgfmanual@check{,;().;\pgfmanual@pretty@lbrace\pgfmanual@pretty@rbrace}%
        \def\pgfmanual@check@{\pgfutil@in@{#1}}%
        \expandafter\pgfmanual@check@\expandafter{\pgfmanual@check}%
        \ifpgfutil@in@ #2\else #3\fi
    },%
    %
    % Used to typeset a single control sequence.
    % #1 is the control sequence's name as a sequence of catcode 12
    % tokens.
    /codeexample/prettyprint/cs/.code={#1},
    %
    % Used to typeset a single control sequence together with one or
    % more arguments.
    %
    % #1 is the control sequence's name (including the backslash as
    % literal string) and
    % #2,#3,...,#9 are the arguments. The number of arguments depends
    % on the 'cs arguments/<CS NAME>' key; it contains the integer
    % number.
    %
    % For example, if
    % |cs arguments/pgfkeys/.initial=1|,
    % the pretty printer invokes
    % |cs with args={\pgfkeys}{<argument>}.
    %
    % If
    % |cs arguments/mycommand/.initial=2|,
    % the pretty printer invokes
    % |cs with args={\pgfkeys}{<argument1>}{<argument2>}.
    % In this case, 'cs with args' needs to be defined in a way which
    % allows to deal with 3 arguments.
    %
    % Please note that the value do not contain braces! The braces
    % need to be inserted manually.
    %
    % Special cases:
    % 1. If end-of-input is encountered BEFORE the expected number of
    % arguments has been found, the following happens:
    % - if not even one (partial) argument has been found, the
    %   /codeexample/prettyprint/cs/.@cmd key will be used instead.
    % - the \ifpgfmanualprettyprinterarghasunmatchedbraces boolean
    %   indicates if the trailing brace is missing.
    /codeexample/prettyprint/cs with args/.code 2 args={#1\{#2\pgfmanualclosebrace},
    %
    % For every identified control sequence, the key
    %    /codeexample/prettyprint/cs arguments/<CSNAME>
    % will be checked. If it exists, it contains an integer with the
    % number of arguments it takes.
    % The <CSNAME> must not contain the '\'.
    /codeexample/prettyprint/cs arguments/pgfkeys/.initial=1,
    %
    % For every identified control sequence, the key
    %    /codeexample/prettyprint/cs/<CSNAME>/.@cmd
    % will be checked. If it exists, it will be used instead of
    % 'cs with args' (with the same special case restrictions for
    % early end-of-input).
    %
    % The <CSNAME> must not contain the '\'.
    %
    % This allows special treatment for special
    % commands like \pgfkeys:
    /codeexample/prettyprint/cs/pgfkeys/.code 2 args={#1\{\pgfmanualprettyprintpgfkeys{#2}\pgfmanualclosebrace},
    %
    % recognise environments:
    /codeexample/prettyprint/cs arguments/begin/.initial=1,
    /codeexample/prettyprint/cs/begin/.code 2 args={#1\{#2\pgfmanualclosebrace},
    /codeexample/prettyprint/cs arguments/end/.initial=1,
    /codeexample/prettyprint/cs/end/.code 2 args={#1\{#2\pgfmanualclosebrace},
    %
    % a point coordinate (#1)
    % Note that '#1' will contain the braces (if there was one),
    /codeexample/prettyprint/point/.code={#1},%
    %
    % a point coordinate with explicit coordinate system: (#1:#2)
    % Note that '#2' will contain the terminating brace (if there was one)
    % #1: the coordinate system name (*without* the leading brace).
    % The leading brace must be re-inserted by this style.
    /codeexample/prettyprint/point with cs/.code 2 args={(#1:#2},%
    %
    % The font / color command to use for comments. Will be set at
        % the beginning of a comment
    /codeexample/prettyprint/comment font/.initial=,%
    % the same with specialised code:
    %/codeexample/prettyprint/point with cs/<CS NAME>/.code 2 args={(#1:#2},%
    %
    %
    % A predefined style which colors every identified token. It's
    % purpose is only debugging.
    /codeexample/prettyprint/colored/.style={%
        /codeexample/prettyprint/key name/.code={\textcolor{red!75!black}{##1}},
        /codeexample/prettyprint/key name with handler/.code 2 args={\textcolor{red!75!black}{##1}/\textcolor{red!90!black}{##2}},
        /codeexample/prettyprint/key value display only/.code={\textcolor{yellow}{##1}},
        /codeexample/prettyprint/cs/.code={\textcolor{green}{##1}},
        /codeexample/prettyprint/cs with args/.code 2 args={\textcolor{green}{##1}\{\textcolor{orange}{##2}\pgfmanualclosebrace},
        /codeexample/prettyprint/cs arguments/pgfkeys/.initial=1,
        /codeexample/prettyprint/cs/pgfkeys/.code 2 args={\textcolor{green}{##1}\{\pgfmanualprettyprintpgfkeys{##2}\pgfmanualclosebrace},
        /codeexample/prettyprint/cs arguments/begin/.initial=1,
        /codeexample/prettyprint/cs/begin/.code 2 args={\textcolor{green}{##1}\{\textcolor{orange}{##2}\pgfmanualclosebrace},
        /codeexample/prettyprint/cs arguments/end/.initial=1,
        /codeexample/prettyprint/cs/end/.code 2 args={\textcolor{green}{##1}\{\textcolor{orange}{##2}\pgfmanualclosebrace},
        /codeexample/prettyprint/word/.code={\textcolor{brown}{##1}},
        /codeexample/prettyprint/point/.code={\textcolor{red}{##1}},%
        /codeexample/prettyprint/point with cs/.code 2 args={(\textcolor{green}{##1}:\textcolor{red}{##2}},%
    },%
    % A further debugging helper.
    /codeexample/prettyprint/colored and verbose/.style={%
        /codeexample/prettyprint/colored,
        /codeexample/prettyprint/key name/.code={\message{[key name=##1]}\textcolor{red!75!black}{##1}},
        /codeexample/prettyprint/key name with handler/.code 2 args={\message{[key name with handler=##1/##2]}\textcolor{red!75!black}{##1}/\textcolor{red!90!black}{##2}},
        /codeexample/prettyprint/key value display only/.code={\def\temp{##1}\message{[key value=\meaning\temp]}\textcolor{yellow}{##1}},
        /codeexample/prettyprint/cs/.code={\message{[cs=##1]}\textcolor{green}{##1}},
        /codeexample/prettyprint/cs with args/.code 2 args={\def\temp{##2}\message{[cs with args={##1}{\meaning\temp}]}\textcolor{green}{##1}\{\textcolor{orange}{##2}\pgfmanualclosebrace},
        /codeexample/prettyprint/word/.code={\message{[word=##1]}\textcolor{brown}{##1}},
        /codeexample/prettyprint/point/.code={\message{[point=##1]}\textcolor{red}{##1}},%
        /codeexample/prettyprint/point with cs/.code 2 args={\message{[point with cs={##1}{##2}]}(\textcolor{green}{##1}:\textcolor{red}{##2}},%
    },%
    %/codeexample/prettyprint/colored,
    %/codeexample/prettyprint/colored and verbose,
}%
```

**作用**：这是整个美化排版器的**可配置接口**。所有识别结果的渲染方式都由这些键决定。逐键说明：

| 键 | 参数 | 作用 |
|---|---|---|
| `/codeexample/typeset listing` | 1 | **公共入口钩子**：`codeexample` 排版代码时调用 `\pgfmanualprettyprintcode{#1}` |
| `/codeexample/prettyprint/key name` | 1 | 渲染键名（默认原样 `#1`） |
| `/codeexample/prettyprint/key name with handler` | 2 | 渲染"带处理器的键"：`#1/#2`（如 `my style/.style` 拆成 `{my style}{.style}`） |
| `/codeexample/prettyprint/key value` | 2 | 渲染键值。默认实现：若存在专用键 `/codeexample/prettyprint/key value/<键名>` 则用之，否则走"样式探测" |
| `/codeexample/prettyprint/key value with style detection` | 2 | 若键名含 `style` 字样，把值 `#2` 再交给 `\pgfmanualprettyprintpgfkeys`（样式值是嵌套键值列表）；否则只显示值 |
| `/codeexample/prettyprint/key value display only` | 1 | 仅显示键值 |
| `/codeexample/prettyprint/word` | 1 | 渲染普通单词（未被识别为任何其它结构的最大非空白 token 序列） |
| `/codeexample/prettyprint/if space is word delim` | 2 | 若"空格是单词分隔符"则执行 `#1` 否则 `#2`（注释提醒：可能没用，慎用） |
| `/codeexample/prettyprint/if is word delim` | 3 | 判断 token `#1` 是否是单词分隔符（`;,();{}` 集合），是则 `#2` 否则 `#3` |
| `/codeexample/prettyprint/cs` | 1 | 渲染单个控制序列（名字为 catcode 12 的序列） |
| `/codeexample/prettyprint/cs with args` | 2 | 渲染"控制序列 + 参数"：`#1\{#2\pgfmanualclosebrace`。参数个数由 `cs arguments/<CSNAME>` 键决定；参数不含花括号，需手工补 `{` `}` |
| `/codeexample/prettyprint/cs arguments/pgfkeys/.initial=1` | — | 声明 `\pgfkeys` 有 1 个花括号参数 |
| `/codeexample/prettyprint/cs/pgfkeys/.code 2 args` | 2 | `\pgfkeys` 专用：参数交给 `\pgfmanualprettyprintpgfkeys` 进一步解析键值列表 |
| `/codeexample/prettyprint/cs arguments/begin` / `cs/begin` | — | 环境开始：`\begin{env}` → `#1\{#2\pgfmanualclosebrace` |
| `/codeexample/prettyprint/cs arguments/end` / `cs/end` | — | 环境结束：同 begin |
| `/codeexample/prettyprint/point` | 1 | 坐标点（`#1` 含括号） |
| `/codeexample/prettyprint/point with cs` | 2 | 带坐标系坐标 `(#1:#2)`（如 `(30:1cm)`；`#1` 是坐标系名、不含前导括号，需自行补 `(`） |
| `/codeexample/prettyprint/comment font` | 1 | 注释字体/颜色命令（注释开始时设置） |
| `/codeexample/prettyprint/colored` | 样式 | **调试样式**：给每类 token 着色（键名红、键值黄、控制序列绿、参数橙、单词棕、点红） |
| `/codeexample/prettyprint/colored and verbose` | 样式 | 更强调试：着色 + 用 `\message` 把每个识别打印到日志 |

末尾两个 `%` 注释行说明：默认不启用调试着色。

---

### 4. 开关宏（第 236–237 行）

```tex
\newif\ifpgfmanualprettyenabled
\pgfmanualprettyenabledtrue
```

**作用**：`\ifpgfmanualprettyenabled` 总开关（**默认开**）。pdflinks 文件中的 `/pdflinks/codeexample links` 键就绑定到这个开关。

---

### 5. `\pgfmanualclosebrace`：闭合花括号（第 239–247 行）

```tex
% User interface command to handle unmatched braces:
%
% It expands to '\}'  unless the preceding argument had unmatched braces.
\def\pgfmanualclosebrace{%
    \ifpgfmanualprettyprinterarghasunmatchedbraces
    \else
        \}%
    \fi
}%
```

**作用**：排版代码中"应有的右花括号"。若前一个参数**括号不匹配**（如输入提前结束），则不输出 `}`，避免产生多余的括号；否则输出 `\}`。这样在输入截断时排版仍能自愈。

---

### 6. 入口 `\pgfmanualprettyprintcode`（第 250–267 行）

```tex
% Typesets '#1', possibly using some sort of pretty printer.
%
% The argument '#1' is expected to be a long token list in which
% 1. all characters have catcode 11 or 12 (normal letters),
% 2. white spaces, tabs and newlines have catcode 13 (are active).
%
% @see \pgfmanualprettyprintpgfkeys
\long\def\pgfmanualprettyprintcode#1{%
%\def\temp{#1}\message{STARTING PRETTY PRINTING for \meaning\temp}%
    \ifpgfmanualprettyenabled
        \begingroup
        \pgfmanualprettyprintstyles
        \pgfmanual@pretty@mainloop#1\pgfmanual@EOI
        \endgroup
    \else
        #1%
    \fi
}%
% DISABLE:
%\long\def\pgfmanualprettyprintcode#1{#1}%
```

**作用**：对外主入口。参数约定：所有字符 catcode 11/12，空白/换行 catcode 13。启用时：组内安装样式（`\pgfmanualprettyprintstyles`）→ 启动主循环 `\pgfmanual@pretty@mainloop`，以 `\pgfmanual@EOI`（结束标记）结尾；关闭时原样输出 `#1`。注释里保留了调试和"一键禁用"的备选定义。

---

### 7. `\pgfmanualprettyprintstyles`：安装样式（第 271–277 行）

```tex
\def\pgfmanualprettyprintstyles{%
%\tracingmacros=2 \tracingcommands=2 \message{PRETTYPRINT INIT}%
    \def\{{\pgfmanual@pretty@lbrace}%
    \def\}{\pgfmanual@pretty@rbrace}%
    \pgfmanual@pretty@installcommenthandler
    \let\pgfmanualprettyprintstyles=\relax
}%
```

**作用**：局部重定义 `\{` 与 `\}` 为固定记号 `\pgfmanual@pretty@lbrace`/`\pgfmanual@pretty@rbrace`（catcode 12 的字面花括号），安装注释处理器，并把自身设为 `\relax`（防止重复安装）。

---

### 8. 注释处理（第 280–303 行）

```tex
\newif\ifpgfmanualprettycommentactive

% we can't use the \@typeset@till@return method for comments because
% the pretty printer needs full control over the token list.
%
% We try a replacement here.
%
% FIXME
% THIS INTRODUCES A NEW GROUP! Does that hurt the pretty printer??
%
\def\pgfmanual@pretty@installcommenthandler{%
    \expandafter\def\pgfmanual@pretty@activepercent{%
        \begingroup%
        \pgfmanualprettycommentactivetrue
        \expandafter\let\pgfmanual@pretty@activenl=\pgfmanual@pretty@recoveraftercomment
        \expandafter\def\pgfmanual@pretty@activepercent{\%}%
        \pgfkeysvalueof{/codeexample/prettyprint/comment font}%\tt
        \%%
    }%
}%
\def\pgfmanual@pretty@recoveraftercomment{%
    \endgroup
    \pgfmanual@pretty@activenl
}%
```

**作用**：把活动 `%`（`\pgfmanual@pretty@activepercent`）重定义为"进入注释模式"：

- 开一个组、置 `\ifpgfmanualprettycommentactive` 为真；
- 把活动换行 `\pgfmanual@pretty@activenl` 临时换成恢复例程 `\pgfmanual@pretty@recoveraftercomment`（注释到换行为止）；
- 应用 `/codeexample/prettyprint/comment font`；
- 输出 `%` 字面量。

`\pgfmanual@pretty@recoveraftercomment`：关组、输出换行。注释里 FIXME 提醒：这引入了新分组，可能影响主循环状态。

---

### 9. 结束标记（第 305 行）

```tex
\def\pgfmanual@EOI{\pgfmanual@EOI}%
```

**作用**：定义"结束标记"宏 `\pgfmanual@EOI`（自指，永不展开）。主循环和收集器用它判断输入是否结束；遇到时会把该 token 放回或跳过。它也是后面收集例程的终止哨兵。

---

### 10. 固定记号定义（第 307–346 行）

```tex
{
    \catcode`\[=0
    \catcode`\\=12
    [gdef[pgfmanual@pretty@backslash{\}%
}
\begingroup
    \catcode`\:=12
    \catcode`\(=12
    \catcode`\)=12
    \gdef\pgfmanual@pretty@colon{:}%
    \gdef\pgfmanual@pretty@lroundbrace{(}%
    \gdef\pgfmanual@pretty@rroundbrace{)}%
    \catcode`\[=1
    \catcode`\]=2
    \catcode`\{=12
    \catcode`\}=12
    \gdef\pgfmanual@pretty@lbrace[{]%
    \gdef\pgfmanual@pretty@rbrace[}]%
    \catcode`\{=1
    \catcode`\}=2
    \catcode`\[=12
    \catcode`\]=12
    \catcode`\,=12
    \catcode`\ =10\relax\gdef\pgfmanual@pretty@space{ }%
    \gdef\pgfmanual@pretty@lbracket{[}%
    \gdef\pgfmanual@pretty@rbracket{]}%
    \gdef\pgfmanual@pretty@comma{,}%
    \catcode`\==12
    \gdef\pgfmanual@pretty@eq{=}%
\endgroup
\begingroup
    \catcode`\%=12
    \gdef\pgfmanual@pretty@percent{%}
    \catcode`\%=13
    \gdef\pgfmanual@pretty@activepercent{%}
    \catcode`\^^M=13
    \gdef\pgfmanual@pretty@activenl{^^M}\endgroup
\begingroup
\catcode`\^^I=13\relax\gdef\pgfmanual@pretty@activetab{^^I}%
\catcode`\ =13\relax\gdef\pgfmanual@pretty@activespace{ }\endgroup
```

**作用**：利用"改变 catcode 后再读入字符"的技巧，**把各个标点/特殊字符固化为全局宏**，供解析器按 token 名（`\ifx` 比较）识别，而不依赖运行时 catcode。固化的记号有：

| 宏 | 内容 | 说明 |
|---|---|---|
| `\pgfmanual@pretty@backslash` | `\`（catcode 12） | 反斜杠标记 |
| `\pgfmanual@pretty@colon` | `:` | 冒号 |
| `\pgfmanual@pretty@lroundbrace` / `rroundbrace` | `(` / `)` | 圆括号 |
| `\pgfmanual@pretty@lbrace` / `rbrace` | `{` / `}`（catcode 12） | 花括号 |
| `\pgfmanual@pretty@space` | 空格 | 空格（catcode 10 读入） |
| `\pgfmanual@pretty@lbracket` / `rbracket` | `[` / `]` | 方括号 |
| `\pgfmanual@pretty@comma` | `,` | 逗号 |
| `\pgfmanual@pretty@eq` | `=` | 等号 |
| `\pgfmanual@pretty@percent` / `activepercent` | `%` | 普通/活动百分号 |
| `\pgfmanual@pretty@activenl` | `^^M`（活动） | 活动换行 |
| `\pgfmanual@pretty@activetab` | `^^I`（活动） | 活动制表符 |
| `\pgfmanual@pretty@activespace` | 空格（活动读入） | 活动空格 |

第一段技巧：`\catcode`\[`=0` 让 `[` 变成转义字符，于是 `[gdef[...` 即 `\gdef\...`，得以在 `\` 是普通字符时定义 `\pgfmanual@pretty@backslash`。

---

### 11. 主循环 `\pgfmanual@pretty@mainloop`（第 348–416 行）

```tex
% loops through all tokens.
% #1 is a single token.
\def\pgfmanual@pretty@mainloop{%
    \def\pgfmanual@pretty@mainloop@currentword{}%
    \pgfmanual@pretty@mainloop@
}%
\long\def\pgfmanual@pretty@mainloop@#1{%
    \def\pgfmanual@loc@TMPa{#1}%
    \let\pgfmanual@pretty@mainloop@NEXT=\pgfmanual@pretty@mainloop@
    \ifx\pgfmanual@loc@TMPa\pgfmanual@EOI
        % stop iteration.
        \pgfmanual@pretty@mainloop@finishword
        \let\pgfmanual@pretty@mainloop@NEXT=\relax
    \else
        \ifpgfmanualprettycommentactive
            #1\kern0pt%
        \else
            \ifx\pgfmanual@loc@TMPa\pgfmanual@pretty@lbracket%
                % we found the start of OPTIONS '[ ... ]'.
                \pgfmanual@pretty@mainloop@finishword
                % Attempt syntax highlighting for pgfkeys:
                \let\pgfmanual@pretty@mainloop@NEXT=\pgfmanual@pretty@pgfkeys
            \else
                \ifx\pgfmanual@loc@TMPa\pgfmanual@pretty@backslash
                    % we found the start of a control sequence '\command'
                    \pgfmanual@pretty@mainloop@finishword
                    %
                    % collect the control sequence name into
                    % \pgfmanual@loc@TMPa, but without the backslash:
                    \let\pgfmanual@loc@TMPa=\pgfutil@empty
                    \let\pgfmanual@pretty@mainloop@NEXT=\pgfmanual@pretty@collectcs@loop
                \else
                    \ifx\pgfmanual@loc@TMPa\pgfmanual@pretty@lroundbrace%
                        \pgfmanual@pretty@mainloop@finishword
                        \let\pgfmanual@pretty@mainloop@NEXT=\pgfmanual@pretty@collectpoint
                    \else
                        \def\pgfmanual@isspace{0}%
                        \ifnum13=\catcode`#1
                            % we found a white space (space, TAB or NL) or comment
                            \def\pgfmanual@isspace{1}%
                        \else
                            \ifnum10=\catcode`#1
                                \def\pgfmanual@isspace{1}%
                            \fi
                        \fi
                        \if\pgfmanual@isspace1%
                            \pgfkeysvalueof{/codeexample/prettyprint/if space is word delim/.@cmd}{%
                                \pgfmanual@pretty@mainloop@finishword
                                #1% ok, show it.
                            }{%
                                % collect the word.
                                \expandafter\def\expandafter\pgfmanual@pretty@mainloop@currentword\expandafter{\pgfmanual@pretty@mainloop@currentword #1}%
                            }%
                        \else
                            \pgfkeysvalueof{/codeexample/prettyprint/if is word delim/.@cmd}{#1}{%
                                \pgfmanual@pretty@mainloop@finishword
                                #1% ok, show the delimiter.
                            }{%
                                % collect the word.
                                \expandafter\def\expandafter\pgfmanual@pretty@mainloop@currentword\expandafter{\pgfmanual@pretty@mainloop@currentword #1}%
                            }\pgfeov%
                        \fi
                    \fi
                \fi
            \fi
        \fi
    \fi
    \pgfmanual@pretty@mainloop@NEXT
}%
```

**作用**：**顶层扫描器**，逐个 token 分派：

- 遇到 `\pgfmanual@EOI` → 收尾当前单词，停止。
- 注释模式中 → 原样输出 token + `\kern0pt`（注释内容直排）。
- `[` → 结束当前单词，转入 `\pgfmanual@pretty@pgfkeys`（**键值列表子解析器**）。
- `\` → 结束单词，转入 `\pgfmanual@pretty@collectcs@loop`（**控制序列收集器**）。
- `(` → 结束单词，转入 `\pgfmanual@pretty@collectpoint`（**坐标点收集器**）。
- catcode 13 或 10 的空白 → 若"空格是词分隔"则结束单词并显示空白，否则把空白并入单词。
- 其它 → 若是词分隔符（`if is word delim`）则结束单词并显示；否则**并入当前单词**（`\pgfmanual@pretty@mainloop@currentword`）。

---

### 12. 单词收尾 `\pgfmanual@pretty@mainloop@finishword`（第 418–425 行）

```tex
\def\pgfmanual@pretty@mainloop@finishword{%
    \ifx\pgfmanual@pretty@mainloop@currentword\pgfutil@empty
    \else
        \def\pgfmanual@loc@TMPa{\pgfkeysvalueof{/codeexample/prettyprint/word/.@cmd}}%
        \expandafter\pgfmanual@loc@TMPa\pgfmanual@pretty@mainloop@currentword\pgfeov
        \let\pgfmanual@pretty@mainloop@currentword=\pgfutil@empty
    \fi
}%
```

**作用**：把累积的单词（若非空）交给 `/codeexample/prettyprint/word` 渲染，然后清空累积器。

---

### 13. 坐标点收集 `\pgfmanual@pretty@collectpoint` 与结束例程（第 427–467 行）

```tex
\def\pgfmanual@pretty@collectpoint{%
    \let\pgfmanualprettyprinterhandlecollectedargsVtwo=\pgfmanual@pretty@collectargs@finish@collectpoint
    \expandafter\pgfmanualprettyprintercollectupto\pgfmanual@pretty@rroundbrace
        {\afterpgfmanual@pretty@collectpoint}%
}
```

```tex
{
\catcode`\:=12
\gdef\pgfmanual@pretty@collectargs@finish@collectpoint#1#2{%
    \expandafter\pgfutil@in@\pgfmanual@pretty@colon{#1}%
    \ifpgfutil@in@
        \def\pgfmanual@pretty@collectpoint@getcoordsystem##1:##2\relax{%
            \begingroup
                \pgfmanual@pretty@restorespaces
                % remove active spaces from ##1:
                \xdef\pgfmanual@pretty@glob@TMPa{##1}%
            \endgroup
            \pgfkeysifdefined{/codeexample/prettyprint/point with cs/\pgfmanual@pretty@glob@TMPa/.@cmd}{%
                \def\pgfmanual@loc@TMPb{\pgfkeysvalueof{/codeexample/prettyprint/point with cs/\pgfmanual@pretty@glob@TMPa/.@cmd}}%
            }{%
                \def\pgfmanual@loc@TMPb{\pgfkeysvalueof{/codeexample/prettyprint/point with cs/.@cmd}}%
            }%
            \expandafter\def\expandafter\pgfmanual@loc@TMPa\expandafter{\expandafter{\pgfmanual@pretty@glob@TMPa}{##2}}%
            \expandafter\pgfmanual@loc@TMPb\pgfmanual@loc@TMPa\pgfeov
        }%
        \if1#2%
            \pgfmanual@pretty@collectpoint@getcoordsystem#1)\relax
        \else
            \pgfmanual@pretty@collectpoint@getcoordsystem#1\relax
        \fi
    \else
        \def\pgfmanual@loc@TMPb{\pgfkeysvalueof{/codeexample/prettyprint/point/.@cmd}}%
        \if1#2%
            \pgfmanual@loc@TMPb(#1)\pgfeov
        \else
            \pgfmanual@loc@TMPb(#1\pgfeov
        \fi
    \fi
}%
}
\def\afterpgfmanual@pretty@collectpoint{\pgfmanual@pretty@mainloop}%
```

**作用**：收集一个 `(...)` 坐标点：

- 用 `\pgfmanualprettyprintercollectupto)` 收集到右括号为止（`#2` 标记是否找到终止符）。
- 内容含 `:` → 视为"坐标系:坐标"（如 `30:1cm`）：拆出坐标系名（去掉活动空格），检查是否有专用渲染键 `/codeexample/prettyprint/point with cs/<坐标系>/.@cmd`，有则用之，否则用通用 `point with cs`；把 `{坐标系名}{余下内容}` 传给渲染。
- 不含 `:` → 普通点：调 `/codeexample/prettyprint/point`，输出 `(内容)`（若未找到终止括号则不加右括号，`#2=0` 时）。
- 结束后回到主循环 `\afterpgfmanual@pretty@collectpoint`。

---

### 14. 控制序列名收集 `\pgfmanual@pretty@collectcs@loop`（第 469–495 行）

```tex
% loops through all tokens, assembling the cs name as it goes.
% #1 is a single token.
\def\pgfmanual@pretty@collectcs@loop#1{%
    \let\pgfmanual@pretty@collectcs@loop@NEXT=\pgfmanual@pretty@collectcs@loop
    \def\pgfmanual@loc@TMPb{#1}%
    \ifx\pgfmanual@loc@TMPb\pgfmanual@EOI
        \def\pgfmanual@pretty@collectcs@loop@NEXT{\pgfmanual@pretty@collectcs@loop@END #1}%
    \else
        % a csname may only use letters. And: only letters have a
        % positive lcccode!
        \ifnum\lccode`#1=0
            \ifx\pgfmanual@loc@TMPb\pgfmanual@attext%
                % ok, we may also accept an `@':
                \edef\pgfmanual@loc@TMPa{\pgfmanual@loc@TMPa #1}%
            \else
                % This here is the first non-letter.
                \def\pgfmanual@pretty@collectcs@loop@NEXT{\pgfmanual@pretty@collectcs@loop@END #1}%
            \fi
        \else
            % continue iterating and assemble the csname...
            \edef\pgfmanual@loc@TMPa{\pgfmanual@loc@TMPa #1}%
        \fi
    \fi
    \pgfmanual@pretty@collectcs@loop@NEXT
}%
\def\afterpgfmanual@pretty@cs{\pgfmanual@pretty@mainloop}%
\def\pgfmanual@attext{@}
```

**作用**：从反斜杠后开始逐 token 拼装控制序列名（不含反斜杠）。判定依据：**只有字母的 `\lccode`（小写字母代码）非零**——即只接受字母；`@` 也允许（手册内部命令如 `\pgfsys@lineto`）。遇到第一个非字母/非 `@` 的 token 即停止，把它留给 `@END` 例程处理（这个 token 可能是一个参数的开头）。`\afterpgfmanual@pretty@cs` 结束后回到主循环。

---

### 15. 控制序列名结束处理 `\pgfmanual@pretty@collectcs@loop@END`（第 497–518 行）

```tex
\def\pgfmanual@pretty@collectcs@loop@END{%
    \pgfkeysifdefined{/codeexample/prettyprint/cs arguments/\pgfmanual@loc@TMPa}{%
        % oh. The collected control sequence expects arguments. That
        % means a lot of work since there are no nestable braces in
        % the token list! All of them have catcode 12... we need to do
        % that manually.
        \let\pgfmanualprettyprinterhandlecollectedargs=\pgfmanual@pretty@collectargs@finish@cs
        \def\pgfmanual@pretty@collectcs@loop@END@next{%
            \pgfmanualprettyprintercollectargcount
                {\pgfkeysvalueof{/codeexample/prettyprint/cs arguments/\pgfmanual@loc@TMPa}}%
                {\afterpgfmanual@pretty@cs}%
        }%
    }{%
        % re-insert the backslash:
        \edef\pgfmanual@loc@TMPa{\pgfmanual@pretty@backslash \pgfmanual@loc@TMPa}%
        % ok, report the macro and continue with the main loop.
        \def\pgfmanual@loc@TMPb{\pgfkeysvalueof{/codeexample/prettyprint/cs/.@cmd}}%
        \expandafter\pgfmanual@loc@TMPb\pgfmanual@loc@TMPa\pgfeov
        \let\pgfmanual@pretty@collectcs@loop@END@next=\afterpgfmanual@pretty@cs
    }%
    \pgfmanual@pretty@collectcs@loop@END@next
}%
```

**作用**：控制序列名收集完成后：

- 若注册了 `cs arguments/<名字>`（该命令带参数）→ 把参数收集例程 `\pgfmanualprettyprinterhandlecollectedargs` 设为 `\pgfmanual@pretty@collectargs@finish@cs`，并按声明的参数个数调用 `\pgfmanualprettyprintercollectargcount`（收集花括号参数）。
- 否则 → 重新加回反斜杠，把完整名字（`\pgfmanual@pretty@backslash + 名字`）交给 `/codeexample/prettyprint/cs` 渲染，然后回主循环。

---

### 16. 花括号参数收集器 `\pgfmanualprettyprintercollectargcount`（第 520–605 行）

```tex
\newif\ifpgfmanualprettyprinterarghasunmatchedbraces

% Collects arguments inside of a token list, dealing with nested
% catcode-12-braces.
%
% #1: is the NUMBER of arguments to collect.
% #2: is TeX code which shall be invoked after
% \pgfmanualprettyprinterhandlecollectedargs has been invoked (see
% below).
%
% PRECONDITION:
%   there is a large token list following
%   \pgfmanualprettyprintercollectargcount with balanced braces. The braces
%   have \catcode 12.
% POSTCONDITION:
%   1.  the arguments will be collected as
%       '<result> := {<first arg>}{<second arg>}',
%   2.1 the macro \pgfmanualprettyprinternumcollectedargs will contain
%       the *actual* number of *completely* collected arguments,
%   2.2 the if \ifpgfmanualprettyprinterarghasunmatchedbraces will be
%       set to \c true if the last found argument had an unmatched brace,
%   3.  then, \pgfmanualprettyprinterhandlecollectedargs{<result>} will be
%       invoked. Just define \pgfmanualprettyprinterhandlecollectedargs
%       properly.
%   Afterwards, #2 will be invoked to recover from the argument
%   collection.
%
%
% Example:
%   \pgfmanualprettyprintercollectargcount{2}{\donnextstep}
%       {_12 first argument }_12 {_12 second argument }_12 next tokens%
%
%   will result in the expansion
%       \pgfmanualprettyprinterhandlecollectedargs{{_1 first argument }_2 {_1 second argument }_2 }
%       \donnextstep
%   next tokens
%
%
%
% ATTENTION:
%   \pgfmanualprettyprinterhandlecollectedargs will be invoked with a SINGLE
%   argument. The argument as such will contain extra braces, one pair
%   of braces for each of the #1 arguments. These braces will have
%   catcode 1 and 2, i.e. they can *really* be used in TeX. Thus, the
%   finish routine will be invoked with
%       \pgfmanualprettyprinterhandlecollectedargs{{<arg>}}
%   for one argument and with
%       \pgfmanualprettyprinterhandlecollectedargs{{<first arg>}{<second arg>}}
%   for two and more arguments. Note the extra set of braces for one
%   arg.
%   It might happen that not all arguments have been found if
%   end-of-input occurred before. The
%   \pgfmanualprettyprinterhandlecollectedargs routine has to check
%   this using the macro \pgfmanualprettyprinternumcollectedargs which
%   contains the actual number of collected args.
%
% @remark This macro checks for the end-of-input indicator, \pgfmanual@EOI. In case it encounters
% \pgfmanual@EOI, it
% 1. stops collecting, leaving the \pgfmanual@EOI as next token to be read,
% 2. sets \ifpgfmanualprettyprinterarghasunmatchedbraces to \iftrue if necessary,
% 3. assigns \pgfmanualprettyprinternumcollectedargs
% 4. invokes the finish routine.
% The \pgfmanual@EOI needs to be collected by following routines in
% this case. You can also use \pgfutil@ifnextchar\pgfmanual@EOI{}{} in
% following routines to check for \pgfmanual@EOI.
\def\pgfmanualprettyprintercollectargcount#1#2{%
    \pgfmanualprettyprinterarghasunmatchedbracesfalse
    \begingroup
    \edef\pgfmanual@loc@csargcount{#1}%
    \toksdef\t@afterpgfmanualprettyprinterhandlecollected=10
    \t@afterpgfmanualprettyprinterhandlecollected={#2}%
    \let\c@pgfmanual@pretty@openbracecount=\c@pgf@counta
    \let\c@pgfmanual@pretty@curargcount=\c@pgf@countb
    % I will track open braces and the number of completely
    % collected arguments here:
    \c@pgfmanual@pretty@openbracecount=0
    \c@pgfmanual@pretty@curargcount=0
    %
    % and I will accumulate the argument token lists as such here:
    \toksdef\t@pgfmanual@currentarg=0
    \toksdef\t@pgfmanual@allargs=1
    \t@pgfmanual@currentarg={}%
    \t@pgfmanual@allargs={}%
    %
    \pgfmanual@pretty@collectargs@loop
}%
```

**作用**：按声明数量收集**花括号参数**。这是最复杂的部分：由于 token 列表中的花括号是 catcode 12（不能作为 TeX 参数分隔），收集器必须**手工跟踪嵌套括号深度**：

- `\c@pgfmanual@pretty@openbracecount`：当前嵌套深度；
- `\c@pgfmanual@pretty@curargcount`：已完整收集的参数个数；
- 两个 token 寄存器分别累积"当前参数"与"全部参数"。
- 收集完成（达到目标个数或输入结束）后调用 `\pgfmanualprettyprinterhandlecollectedargs{<结果>}`，再执行 `#2`（恢复例程）。
- 结果中每个参数都包上**真正的 catcode 1/2 花括号**（例子里 `{_1 ... _2}` 表示 catcode 1/2 的括号），因此可直接用于 TeX。
- 细节：输入结束（EOI）时，若括号未闭合则置 `\ifpgfmanualprettyprinterarghasunmatchedbraces` 为真；把 EOI 放回 token 流供后续例程处理；`\pgfmanualprettyprinternumcollectedargs` 记录实际收集数（调用者需检查是否齐全）。

---

### 17. 参数收集主循环 `\pgfmanual@pretty@collectargs@loop`（第 607–703 行）

```tex
% loops through all tokens, collecting the required number of
% arguments. This involves to track nested braces manually.
% #1 is a single token.
\def\pgfmanual@pretty@collectargs@loop#1{%
    \let\pgfmanual@pretty@collectargs@loop@NEXT=\pgfmanual@pretty@collectargs@loop
    \def\pgfmanual@loc@TMPc{#1}%
    \ifx\pgfmanual@loc@TMPc\pgfmanual@EOI
        \ifnum\c@pgfmanual@pretty@openbracecount>0
            \ifpgfmanualpdfwarnings
                \pgfplots@warning{The pretty printer did not found the closing curly brace!? This will potentially lead to display errors}%
            \fi
        \fi
        \edef\pgfmanual@pretty@collectargs@loop@NEXT{%
            \noexpand\endgroup
            \ifnum\c@pgfmanual@pretty@openbracecount>0
                \noexpand\pgfmanualprettyprinterarghasunmatchedbracestrue
            \fi
            \noexpand\def\noexpand\pgfmanualprettyprinternumcollectedargs{\the\c@pgfmanual@pretty@curargcount}%
            \noexpand\pgfmanualprettyprinterhandlecollectedargs{\the\t@pgfmanual@allargs\the\t@pgfmanual@currentarg}%
            \the\t@afterpgfmanualprettyprinterhandlecollected
            \noexpand\pgfmanual@EOI% <- put this token back into token list!
        }%
    \else
        \ifpgfmanualprettycommentactive
            \t@pgfmanual@currentarg=\expandafter{\the\t@pgfmanual@currentarg#1}%
            \ifx\pgfmanual@loc@TMPc\pgfmanual@pretty@activenl
                \pgfmanualprettycommentactivefalse
            \fi
        \else
            \ifx\pgfmanual@loc@TMPc\pgfmanual@pretty@activepercent
                \t@pgfmanual@currentarg=\expandafter{\the\t@pgfmanual@currentarg#1}%
                \pgfmanualprettycommentactivetrue
            \else
                \ifx\pgfmanual@loc@TMPc\pgfmanual@pretty@lbrace
                    \advance\c@pgfmanual@pretty@openbracecount by1
                    \ifnum\c@pgfmanual@pretty@openbracecount>1
                        \t@pgfmanual@currentarg=\expandafter{\the\t@pgfmanual@currentarg#1}%
                    \fi
                \else
                    \ifx\pgfmanual@loc@TMPc\pgfmanual@pretty@rbrace
                        \advance\c@pgfmanual@pretty@openbracecount by-1
                        \ifnum\c@pgfmanual@pretty@openbracecount=0
                            % we have one complete argument ready!
                            % append it -- with REAL braces if needed:
                            \edef\pgfmanual@loc@TMPc{\the\t@pgfmanual@allargs{\the\t@pgfmanual@currentarg}}%
                            \t@pgfmanual@allargs=\expandafter{\pgfmanual@loc@TMPc}%
                            \t@pgfmanual@currentarg={}%
                            %
                            % check it we need more arguments:
                            \advance\c@pgfmanual@pretty@curargcount by1
                            \ifnum\c@pgfmanual@pretty@curargcount=\pgfmanual@loc@csargcount\relax
                                \edef\pgfmanual@pretty@collectargs@loop@NEXT{%
                                    \noexpand\endgroup
                                    \noexpand\def\noexpand\pgfmanualprettyprinternumcollectedargs{\the\c@pgfmanual@pretty@curargcount}%
                                    \noexpand\pgfmanualprettyprinterhandlecollectedargs{\the\t@pgfmanual@allargs}%
                                    \the\t@afterpgfmanualprettyprinterhandlecollected
                                }%
                            \fi
                        \else
                            \t@pgfmanual@currentarg=\expandafter{\the\t@pgfmanual@currentarg#1}%
                        \fi
                    \else
                        \ifnum13=\catcode`#1
                            % we found a white space (space, TAB or NL) or comment
                            \t@pgfmanual@currentarg=\expandafter{\the\t@pgfmanual@currentarg#1}%
                        \else
                            \ifnum10=\catcode`#1
                                % we found a white space (space, TAB
                                % or NL) with unexpected catcode
                                \t@pgfmanual@currentarg=\expandafter{\the\t@pgfmanual@currentarg#1}%
                            \else
                                \ifnum\c@pgfmanual@pretty@openbracecount=0
                                    \ifpgfmanualpdfwarnings
                                        \begingroup
                                        \toks4{#1}%
                                        \pgfplots@warning{The pretty printer did not find the expected \pgfmanual@loc@csargcount\space arguments (only token \the\toks4 )}%
                                        \endgroup
                                    \fi
                                    \edef\pgfmanual@pretty@collectargs@loop@NEXT{%
                                        \noexpand\endgroup
                                        \noexpand\def\noexpand\pgfmanualprettyprinternumcollectedargs{\the\c@pgfmanual@pretty@curargcount}%
                                        \noexpand\pgfmanualprettyprinterhandlecollectedargs{\the\t@pgfmanual@allargs\the\t@pgfmanual@currentarg}%
                                        \the\t@afterpgfmanualprettyprinterhandlecollected
                                        \noexpand#1% <- put this token back into token list!
                                    }%
                                \else
                                    \t@pgfmanual@currentarg=\expandafter{\the\t@pgfmanual@currentarg#1}%
                                \fi
                            \fi
                        \fi
                    \fi
                \fi
            \fi
        \fi
    \fi
    \pgfmanual@pretty@collectargs@loop@NEXT
}%
```

**作用**：参数收集的逐 token 状态机：

- **EOI**：若括号未闭合 → 置 unmatched 标志（开警告时提示）；结束组，把已收集内容（`allargs + 当前残片`）交给回调，**把 EOI 放回** token 流。
- **注释模式**：内容追加进当前参数；到换行退出注释模式。
- **活动 `%`**：进入注释模式。
- **`{`**：深度 +1（只有嵌套时才把 `{` 本身存进内容；最外层 `{` 不存，作为参数边界）。
- **`}`**：深度 -1；归零 → 完成一个参数：把它（包上真花括号）追加到 `allargs`，参数计数 +1；若达到目标个数 → 结束回调；否则继续收集下一个。
- **空白**（catcode 13/10）：存入内容。
- **其它字符且深度=0**（非预期的参数外 token）：警告"没找到预期的 N 个参数"，把该 token **放回** token 流后结束（让主循环重新处理它）。
- 深度>0：存入内容。

---

### 18. `collectupto` 系列：收集到分隔符为止（第 705–827 行）

```tex
\newif\ifpgfmanualprettyprinterfoundterminator

\def\pgfmanualprettyprinterhandlecollectedargsVtwo@default#1#2{%
    \if1#2%
        \pgfmanualprettyprinterfoundterminatortrue
    \else
        \pgfmanualprettyprinterfoundterminatorfalse
    \fi
    \pgfmanualprettyprinterhandlecollectedargs{#1}%
}%
\def\pgfmanualprettyprintercollectupto@restore@callback{%
    \let\pgfmanualprettyprinterhandlecollectedargsVtwo=\pgfmanualprettyprinterhandlecollectedargsVtwo@default
}%
\pgfmanualprettyprintercollectupto@restore@callback

% Collects tokens inside of a token list up to a single delimiting token, dealing with nested
% catcode-12-braces.
%
% #1: list of tokens, each of which is marking the end. It won't be collected.
% #2: is code to invoke after
% \pgfmanualprettyprinterhandlecollectedargsVtwo has been invoked.
%
% PRECONDITION:
%   there is a large token list following
%   \pgfmanualprettyprintercollectargcount with balanced braces. The braces
%   have \catcode 12.
% POSTCONDITION:
%   - the arguments will be collected as
%       '<result> := <token list>'
%   and then,
%       \pgfmanualprettyprinterhandlecollectedargsVtwo{<result>}{<found terminator>? 1 : 0} will be
%   invoked. Just define
%       \pgfmanualprettyprinterhandlecollectedargsVtwo
%   properly.
%   Then, #2 will be invoked.
%
% @see \pgfmanualprettyprintercollectargcount for more details.
%
\def\pgfmanualprettyprintercollectupto#1#2{%
    \pgfmanualprettyprinterarghasunmatchedbracesfalse
    \def\pgfmanualprettyprinterterminator{}%
    \begingroup
    \def\pgfmanual@loc@delimittokens{#1}%
    \toksdef\t@afterpgfmanualprettyprinterhandlecollected=10
    \t@afterpgfmanualprettyprinterhandlecollected={#2}%
    %
    \let\c@pgfmanual@pretty@openbracecount=\c@pgf@counta
    % I will track open braces here:
    \c@pgfmanual@pretty@openbracecount=0
    %
    % and I will accumulate the argument token lists as such here:
    \toksdef\t@pgfmanual@currentarg=0
    \t@pgfmanual@currentarg={}%
    %
    \pgfmanual@pretty@collectupto@loop
}%

% Stores the token that marks the end in the first argument of
% \pgfmanualprettyprintercollectupto.  For example if the token list was {,]}
% and ] was encountered first, then \pgfmanualprettyprinterterminator will
% be ].
\def\pgfmanualprettyprinterterminator{}
```

**作用**：收集到**任意一个分隔符**为止的例程（`\pgfmanualprettyprintercollectupto{分隔符列表}{后续代码}`）：

- 结果通过 `\pgfmanualprettyprinterhandlecollectedargsVtwo{<内容>}{<是否找到终止符:1/0>}` 传出（默认实现再转调 `\pgfmanualprettyprinterhandlecollectedargs`，并置 `\ifpgfmanualprettyprinterfoundterminator`）。
- 实际找到的终止符存进 `\pgfmanualprettyprinterterminator`（供调用方"重新插入"被吃掉的逗号/括号）。
- 括号嵌套同样手工跟踪（`\c@pgfmanual@pretty@openbracecount`）。

`\pgfmanual@pretty@collectupto@loop`（768–827 行）是它的逐 token 状态机：与参数收集类似，但遇到**分隔符集合**中的 token（且当前不在括号内）即停止；`%` 注释、括号嵌套、空白都照常累积。遇到 EOI 时同样恢复回调并放回 EOI。

---

### 19. 控制序列参数的最终渲染 `\pgfmanual@pretty@collectargs@finish@cs`（第 829–857 行）

```tex
\def\pgfmanual@pretty@collectargs@finish@cs#1{%
    \def\pgfmanual@pretty@collectargs@finish@cs@hasargs{1}%
    \ifnum\pgfmanualprettyprinternumcollectedargs=0
        \ifpgfmanualprettyprinterarghasunmatchedbraces
        \else
            \def\pgfmanual@pretty@collectargs@finish@cs@hasargs{0}%
        \fi
    \fi
    \if\pgfmanual@pretty@collectargs@finish@cs@hasargs1%
        % report the macro and its arguments:
        \pgfkeysifdefined{/codeexample/prettyprint/cs/\pgfmanual@loc@TMPa/.@cmd}{%
            % oh, we have a separate routine for this macro! Ok, use it:
            \edef\pgfmanual@loc@TMPb{\noexpand\pgfkeysvalueof{/codeexample/prettyprint/cs/\pgfmanual@loc@TMPa/.@cmd}}%
        }{%
            % use the generic routine:
            \edef\pgfmanual@loc@TMPb{\noexpand\pgfkeysvalueof{/codeexample/prettyprint/cs with args/.@cmd}}%
        }%
        % re-insert the backslash:
        \edef\pgfmanual@loc@TMPa{{\pgfmanual@pretty@backslash\pgfmanual@loc@TMPa}}%
        \expandafter\pgfmanual@loc@TMPb\pgfmanual@loc@TMPa #1\pgfeov
    \else
        % Oh. We probably got |\pgfkeys| instead of |\pgfkeys{arg}|
        % re-insert the backslash:
        \edef\pgfmanual@loc@TMPa{{\pgfmanual@pretty@backslash\pgfmanual@loc@TMPa}}%
        \edef\pgfmanual@loc@TMPb{\noexpand\pgfkeysvalueof{/codeexample/prettyprint/cs/.@cmd}}%
        \expandafter\pgfmanual@loc@TMPb\pgfmanual@loc@TMPa\pgfeov
        #1\relax% simply typeset any encountered tokens after the control sequence.
    \fi
}%
```

**作用**：控制序列 + 参数收集完成后的回调：

- **有参数**（`numcollectedargs>0`，或括号未匹配但也算）→ 若该命令有专用键 `/codeexample/prettyprint/cs/<名字>/.@cmd` 则用它，否则用通用 `/codeexample/prettyprint/cs with args/.@cmd`；把 `{带反斜杠的命令名}` 与已收集参数 `#1` 一起传过去渲染。
- **无参数**（只收集到 0 个完整参数且括号匹配——比如源码是 `\pgfkeys` 而非 `\pgfkeys{...}`）→ 退化为普通 `/codeexample/prettyprint/cs` 渲染，剩下的 `#1\relax` 原样直排。

---

### 20. 键值列表解析器入口（第 859–890 行）

```tex
% A user macro which pretty prints a set of keys.
%
% If '#1' is NOT an argument for \pgfkeys,
% \pgfmanualprettyprintpgfkeys will try to recognise at least control
% sequences (in the same way as usual). Thus, you can even use this
% method if there *could* be pgfkeys arguments in an automated pretty
% printing environment.
%
% However, '#1' should only have catcode 12 characters with the
% exception of catcode 13 for newlines, spaces and comments.
\long\def\pgfmanualprettyprintpgfkeys#1{%
    \ifpgfmanualprettyenabled
        \begingroup
        \pgfmanualprettyprintstyles
        \pgfmanual@pretty@pgfkeys@loop#1\pgfmanual@EOI
        \endgroup
    \else
        #1%
    \fi
}

\def\pgfmanual@pretty@pgfkeys{%
    \let\pgfmanualprettyprinterhandlecollectedargsVtwo=\pgfmanual@pretty@pgfkeys@start
    \pgfmanualprettyprintercollectupto]{\pgfmanual@pretty@mainloop}%%
}%
\long\def\pgfmanual@pretty@pgfkeys@start#1#2{%
    [%
    \pgfmanual@pretty@pgfkeys@loop#1\pgfmanual@EOI
    \if1#2%
        ]%
    \fi
}%
```

**作用**：

- `\pgfmanualprettyprintpgfkeys{#1}`：对外公开的"键集合排版"入口（可独立使用，即使 `#1` 不真是 `\pgfkeys` 参数，至少也能识别其中的控制序列）。
- `\pgfmanual@pretty@pgfkeys`：主循环遇到 `[` 时进入——用 `collectupto]` 收集到右方括号，回调 `\pgfmanual@pretty@pgfkeys@start`：输出 `[`，对收集到的内容跑 `\pgfmanual@pretty@pgfkeys@loop`（键值子解析器），若确实找到了 `]`（`#2=1`）则补 `]`，然后回到主循环。

---

### 21. 键值子解析器主循环 `\pgfmanual@pretty@pgfkeys@loop`（第 891–942 行）

```tex
% iterates through single tokens, detecting key names and values while
% it goes.
\long\def\pgfmanual@pretty@pgfkeys@loop#1{%
    \def\pgfmanual@loc@TMPa{#1}%
    \ifx\pgfmanual@loc@TMPa\pgfmanual@EOI
        \def\pgfmanual@pretty@pgfkeys@loop@NEXT{\relax}%
    \else
        \def\pgfmanual@pretty@pgfkeys@loop@NEXT{\pgfmanual@pretty@pgfkeys@loop}%
        \ifpgfmanualprettycommentactive
            #1\kern0pt%
        \else
            \ifnum13=\catcode`#1
                % we found a white space (space, TAB or NL) or comment
                #1%
            \else
                \ifx\pgfmanual@loc@TMPa\pgfmanual@pretty@comma%
                    %\let\pgfmanual@pretty@pgfkeys@loop@NEXT=\pgfmanual@pretty@pgfkeys@checkforEOI
                    ,%
                \else
                    \ifnum10=\catcode`#1
                        % another white space... I thought they'd have
                        % catcode 13. doesn't matter.
                        #1%
                    \else
                        \ifx\pgfmanual@loc@TMPa\pgfmanual@pretty@lbrace
                            % braces may not occur in the first place -
                            % but there are circumstances where it is
                            % convenient to deal with them here (when
                            % processing arguments of styles)
                            % Do it.
                            #1%
                        \else
                            \ifx\pgfmanual@loc@TMPa\pgfmanual@pretty@rbrace
                                #1%
                            \else
                                % found the beginning of a key!
                                % We will collect the key name into
                                % \toks0.
                                \toks0={}%
                                %
                                % Handle it:
                                % FIXME what if we found an opening brace!?
                                \def\pgfmanual@pretty@pgfkeys@loop@NEXT{\pgfmanual@pretty@pgfkeys@collectkey #1}%
                            \fi
                        \fi
                    \fi
                \fi
            \fi
        \fi
    \fi
    \pgfmanual@pretty@pgfkeys@loop@NEXT
}%
```

**作用**：键值列表扫描：

- EOI → 结束。
- 注释模式 → 直排。
- 空白（catcode 13/10）、逗号、花括号 → 原样输出。
- **其它 token → 认为是一个键的开始**：清空 `\toks0`，转入 `\pgfmanual@pretty@pgfkeys@collectkey` 收集键名（把当前 token `#1` 作为键名第一个字符传入）。

---

### 22. 键名收集 `\pgfmanual@pretty@pgfkeys@collectkey`（第 943–1038 行）

```tex
\def\pgfmanual@pretty@pgfkeys@collectkey#1{%
    \def\pgfmanual@loc@TMPb{#1}%
    \def\pgfmanual@pretty@pgfkeys@collectkey@next{\pgfmanual@pretty@pgfkeys@collectkey}%
    \ifx\pgfmanual@loc@TMPb\pgfmanual@EOI
        % finish key name.
        \edef\pgfmanual@loc@TMPb{\the\toks0 }%
        \ifx\pgfmanual@loc@TMPb\pgfutil@empty
        \else
            \expandafter\pgfmanual@pretty@pgfkeys@processkey\expandafter{\the\toks0 }%
        \fi
        \def\pgfmanual@pretty@pgfkeys@collectkey@next{\relax}%
    \else
        \ifx\pgfmanual@loc@TMPb\pgfmanual@pretty@eq
            % finish key name.
            \expandafter\pgfmanual@pretty@pgfkeys@processkey\expandafter{\the\toks0 }%
            #1%
            % now, we do the same with the value - we collect it into
            % \toks0.
            \toks0={}%
            \def\pgfmanual@pretty@pgfkeys@collectvalue@hasconsumedspaces{0}%
            \def\pgfmanual@pretty@pgfkeys@collectkey@next{\pgfmanual@pretty@pgfkeys@collectvalue}%
        \else
            \ifx\pgfmanual@loc@TMPb\pgfmanual@pretty@comma
                % finish key name.
                \expandafter\pgfmanual@pretty@pgfkeys@processkey\expandafter{\the\toks0 }%
                #1%
                \def\pgfmanual@pretty@pgfkeys@collectkey@next{\pgfmanual@pretty@pgfkeys@loop}%
            \else
                \ifx\pgfmanual@loc@TMPb\pgfmanual@pretty@activenl
                    % finish key name before newline. This is not
                    % necessarily as in TeX, but its simpler here
                    % because we don't need special cases for comments
                    % and we don't need to gobble following white
                    % spaces.
                    \expandafter\pgfmanual@pretty@pgfkeys@processkey\expandafter{\the\toks0 }%
                    #1%
                    \def\pgfmanual@pretty@pgfkeys@collectkey@next{\pgfmanual@pretty@pgfkeys@loop}%
                \else
                    \ifx\pgfmanual@loc@TMPb\pgfmanual@pretty@backslash
                        % This is confusing. I simply try to invoke
                        % the control sequence code and recover as
                        % good as possible. Let's see if that's
                        % useful.
                        \edef\pgfmanual@loc@TMPb{\the\toks0 }%
                        \ifx\pgfmanual@loc@TMPb\pgfutil@empty
                        \else
                            \expandafter\pgfmanual@pretty@pgfkeys@processkey\expandafter{\the\toks0 }%
                        \fi
                        %
                        % we found the start of a control sequence '\command':
                        %
                        % collect the control sequence name into
                        % \pgfmanual@loc@TMPa, but without the backslash:
                        \begingroup
                        \let\pgfmanual@loc@TMPa=\pgfutil@empty
                        \def\afterpgfmanual@pretty@cs{%
                            \endgroup
                            \pgfmanual@pretty@pgfkeys@loop
                        }%
                        \def\pgfmanual@pretty@pgfkeys@collectkey@next{\pgfmanual@pretty@collectcs@loop}%
                    \else
                        \ifx\pgfmanual@loc@TMPb\pgfmanual@pretty@lbrace
                            % Braces in key names are allowed (if they
                            % are not the first character of a key
                            % name)
                            \def\pgfmanualprettyprinterhandlecollectedargs##1{%
                                \toks1={##1}%
                                \edef\pgfmanual@loc@TMPc{%
                                    \the\toks0 \pgfmanual@pretty@lbrace \the\toks1
                                    \ifpgfmanualprettyprinterarghasunmatchedbraces
                                    \else
                                        \pgfmanual@pretty@rbrace
                                    \fi
                                }%
                                \toks0=\expandafter{\pgfmanual@loc@TMPc}%
                            }%
                            \def\pgfmanual@pretty@pgfkeys@collectkey@next{%
                                \pgfmanualprettyprintercollectargcount{1}{\pgfmanual@pretty@pgfkeys@collectkey}%
                                #1%
                            }%
                        \else
                            \ifx\pgfmanual@loc@TMPb\pgfmanual@pretty@rbrace
                                \expandafter\pgfmanual@pretty@pgfkeys@processkey\expandafter{\the\toks0 }%
                                #1%
                                \def\pgfmanual@pretty@pgfkeys@collectkey@next{\pgfmanual@pretty@pgfkeys@loop}%
                            \else
                                \toks0=\expandafter{\the\toks0 #1}%
                            \fi
                        \fi
                    \fi
                \fi
            \fi
        \fi
    \fi
    \pgfmanual@pretty@pgfkeys@collectkey@next
}%
```

**作用**：**键名收集状态机**（把键名累积进 `\toks0`），遇到各种终结符时把键名交给 `\pgfmanual@pretty@pgfkeys@processkey`：

- **EOI** → 收尾键名并结束。
- **`=`** → 收尾键名，输出 `=`，进入**值收集**（`\pgfmanual@pretty@pgfkeys@collectvalue`）。
- **`,`** → 收尾键名（无值），输出逗号，回到主循环。
- **活动换行** → 收尾键名，输出换行，回主循环。
- **反斜杠** → 先把已收集的键名收尾，然后把 `\` 交给控制序列收集器（`collectcs@loop`），结束后回主循环——支持"键名里出现控制序列"（如 `foo/\bar` 之类）。
- **`{`** → 键名允许含括号（非首字符）：用 `collectargcount{1}` 收集一个参数并把结果拼进键名（含 catcode 12 括号），继续收集键名。
- **`}`** → 收尾键名，输出 `}`，回主循环。
- **其它** → 追加进 `\toks0`，继续。

---

### 23. 键值收集 `\pgfmanual@pretty@pgfkeys@collectvalue`（第 1039–1073 行）

```tex
\def\pgfmanual@pretty@pgfkeys@collectvalue#1{%
    \def\pgfmanual@loc@TMPb{#1}%
    \let\pgfmanual@pretty@pgfkeys@collectvalue@next=\pgfmanual@pretty@pgfkeys@collectvalue
    \ifx\pgfmanual@loc@TMPb\pgfmanual@EOI
        % the key value is empty.
        %\expandafter\pgfmanual@pretty@pgfkeys@processvalue\expandafter{\the\toks0 }%
        \let\pgfmanual@pretty@pgfkeys@collectvalue@next=\relax
    \else
        \def\pgfmanual@pretty@isconsumed{0}%
        \if\pgfmanual@pretty@pgfkeys@collectvalue@hasconsumedspaces0%
            \ifnum13=\catcode`#1
                % we found a white space (space, TAB or NL)
                #1%
                \def\pgfmanual@pretty@isconsumed{1}%
            \else
                \ifnum10=\catcode`#1
                    % another white space... I thought they'd have
                    % catcode 13. doesn't matter.
                    \def\pgfmanual@pretty@isconsumed{1}%
                    #1%
                \fi
            \fi
        \fi
        \if\pgfmanual@pretty@isconsumed0%
            \def\pgfmanualprettyprinterhandlecollectedargsVtwo##1##2{\pgfmanual@pretty@pgfkeys@processvalue{##1}}% the braces will be handled separately.
            \def\pgfmanual@pretty@pgfkeys@collectvalue@next{%
                \pgfmanualprettyprintercollectupto{,]}{\afterpgfmanual@pretty@collectargs@finish@value}#1%
            }%
        \fi
    \fi
    \pgfmanual@pretty@pgfkeys@collectvalue@next
}%
\def\afterpgfmanual@pretty@collectargs@finish@value{%
    \expandafter\pgfmanual@pretty@pgfkeys@loop\pgfmanualprettyprinterterminator% re-insert the gobbled comma here!
}%
```

**作用**：**键值收集**：

- 先吃掉键名与 `=` 之间的空白（`hasconsumedspaces` 标记只处理一次前导空白）。
- 然后用 `\pgfmanualprettyprintercollectupto{,]}` 收集**到逗号或右方括号为止**的值；回调把值交给 `\pgfmanual@pretty@pgfkeys@processvalue{<值>}`。
- `\afterpgfmanual@pretty@collectargs@finish@value`：把被吃掉的终止符（逗号或 `]`）重新放回主循环输出（`\pgfmanualprettyprinterterminator` 记录了这个终止符）。
- EOI → 值结束（值为空）。

---

### 24. 空格恢复 `\pgfmanual@pretty@restorespaces`（第 1075 行）

```tex
{\catcode`\^^M=13 \catcode`\ =13\relax\catcode`\%=13\relax\gdef\pgfmanual@pretty@restorespaces{\def%{\pgfmanual@pretty@percent}\def^^M{\pgfmanual@pretty@space}\def {\pgfmanual@pretty@space}}}
```

**作用**：定义"恢复活动空白"的例程：把活动 `%`、活动换行 `^^M`、活动空格重新定义为固定记号（`\pgfmanual@pretty@percent`、`\pgfmanual@pretty@space`），用于在键名/坐标系名中把活动空白还原为可比较的普通记号。

---

### 25. 键名处理 `\pgfmanual@pretty@pgfkeys@processkey`（第 1077–1106 行）

```tex
% #1: the key's name
\def\pgfmanual@pretty@pgfkeys@processkey#1{%
    \begingroup
        \pgfmanual@pretty@restorespaces
        % remember this key name! It is used when we are dealing with
        % its value later... (if it has a value)
        \xdef\pgfmanual@pretty@pgfkeys@collectkey@keyname{#1}%
    \endgroup
    %
    % check if it is a handled key. FIXME: this could be done in a
    % rigorous way! This here assumes that all key handlers start with
    % '.' and the '.' occurs never right after a '/' otherwise:
    \def\pgfmanual@loc@TMPa{\pgfutil@in@{/.}}%
    \expandafter\pgfmanual@loc@TMPa\expandafter{\pgfmanual@pretty@pgfkeys@collectkey@keyname}%
    \ifpgfutil@in@
        % split into key name and handler name...
        \def\pgfmanual@pretty@splitit##1/.##2\relax{%
            \def\pgfmanual@loc@TMPb{{##1}{.##2}}%
        }%
        \expandafter\pgfmanual@pretty@splitit\pgfmanual@pretty@pgfkeys@collectkey@keyname\relax
        %
        % report key name AND handler:
        \def\pgfmanual@loc@TMPa{\pgfkeysvalueof{/codeexample/prettyprint/key name with handler/.@cmd}}%
        \expandafter\pgfmanual@loc@TMPa\pgfmanual@loc@TMPb\pgfeov
    \else
        % report key name ...
        \def\pgfmanual@loc@TMPa{\pgfkeysvalueof{/codeexample/prettyprint/key name/.@cmd}}%
        \expandafter\pgfmanual@loc@TMPa\pgfmanual@pretty@pgfkeys@collectkey@keyname\pgfeov
    \fi
}
```

**作用**：处理一个完整的键名：

1. 恢复活动空格，把规范化后的键名全局记住（`\pgfmanual@pretty@pgfkeys@collectkey@keyname`），供后续处理它的值时使用。
2. **检测是否带处理器**：检查键名是否含 `/.`（假定处理器都以 `.` 开头且 `/` 后不直接跟 `.`；注释自嘲：这不够严谨，FIXME）。含 `/.` → 用模式 `##1/.##2` 拆成 `{键名}{.处理器名}`，交给 `/codeexample/prettyprint/key name with handler` 渲染；否则 → 交给 `/codeexample/prettyprint/key name` 渲染。

---

### 26. 键值处理 `\pgfmanual@pretty@pgfkeys@processvalue`（第 1107–1120 行）

```tex
\def\pgfmanual@pretty@pgfkeys@processvalue#1{%
    % report or process the value, depending on the keyname.
    % After all, it *may* be a style which needs to be pretty printed
    % as well.
    \pgfkeysifdefined{/codeexample/prettyprint/key value/\pgfmanual@pretty@pgfkeys@collectkey@keyname/.@cmd}{%
        % oh, we have a separate routine for this macro! Ok, use it:
        \edef\pgfmanual@loc@TMPb{\noexpand\pgfkeysvalueof{/codeexample/prettyprint/key value/\pgfmanual@pretty@pgfkeys@collectkey@keyname/.@cmd}}%
    }{%
        % use the generic routine:
        \edef\pgfmanual@loc@TMPb{\noexpand\pgfkeysvalueof{/codeexample/prettyprint/key value/.@cmd}}%
    }%
    \edef\pgfmanual@loc@TMPa{{\pgfmanual@pretty@pgfkeys@collectkey@keyname}}%
    \expandafter\pgfmanual@loc@TMPb\pgfmanual@loc@TMPa{#1}\pgfeov
}
```

**作用**：处理键值：若存在**该键专用的值处理键** `/codeexample/prettyprint/key value/<键名>/.@cmd` 则用之，否则用通用的 `/codeexample/prettyprint/key value/.@cmd`；传入 `{键名}{值}` 两个参数。（通用实现会做"样式探测"——值含 `style` 时递归排版为嵌套键值列表。）

---

## 三、整体数据流（供快速理解）

```text
codeexample 排版触发
   │
   ▼
\pgfmanualprettyprintcode{<verbatim token 流>}
   │ 安装 \pgfmanualprettyprintstyles（\{ → 固定记号、注释处理器）
   ▼
\pgfmanual@pretty@mainloop   （主循环，逐 token）
   ├─ [  → \pgfmanual@pretty@pgfkeys（键值列表子解析器）
   │         ├─ collectupto ] 取到键值区
   │         └─ pgfkeys@loop → collectkey → (= 时) collectvalue
   │               └─ processkey / processvalue → 渲染钩子
   ├─ \  → collectcs@loop（收集控制序列名）
   │         └─ 注册过参数个数？→ collectargcount（收集花括号参数）→ finish@cs
   │           否则 → /codeexample/prettyprint/cs 渲染
   ├─ (  → collectpoint（收集坐标点到 )）
   │         └─ 含 : ？→ point with cs（拆坐标系）:  point 渲染
   ├─ %（活动）→ 注释模式（直排到换行）
   └─ 其它 → 单词累积 → finishword → /codeexample/prettyprint/word 渲染
   │
   ▼
每个渲染钩子由 pgfmanual.pdflinks.code.tex（自动链接）或
pgfmanual-en-macros.tex（条目环境）覆盖，实现 PDF 交叉引用 / 着色。
```

---

## 四、文件间关系

- **上游**：被 `pgfmanual-en-macros.tex` 的 `codeexample` 环境调用（经 `/codeexample/typeset listing` 钩子）。
- **下游**：本文件只负责"识别结构并渲染"；是否生成超链接由 `pgfmanual.pdflinks.code.tex` 覆盖同一批 `/codeexample/prettyprint/...` 键决定（例如 `key name/.code={\pgfmanualpdfref{##1}{##1}}`）。
- **约定**：输入必须是 verbatim 读入的 token 流（catcode 11/12 + 活动空白），花括号是 catcode 12、需手工跟踪嵌套。

---

*本 md 由代码分析自动生成，原文完整保留于上方各代码块中。*

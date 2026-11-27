# Lua 文档字符串翻译规范（PGF/TikZ 手册补齐翻译）

## 任务背景
PGF/TikZ 官方手册（F:\pgf\pgfmanual.pdf）的图形绘制（graph drawing）章节正文大量由
`\includeluadocumentationof{...}` 从 TeX Live 树中的 Lua 文件注释生成（DocumentParser 解析）。
这些内容此前为英文，需译为简体中文。你负责翻译指定批次中的 Lua 文件（清单见你的任务消息）。

- 源树根：`C:\texlive\2026\texmf-dist\tex\generic\pgf\graphdrawing\lua\pgf\`
- **原文备份（只读基准，禁止修改）**：`F:\pgf\_lua_orig_backup\`（整树备份，回退用）
- 术语表：先读 `F:\pgf\TRANSLATION-GUIDE.md`（约 70 条统一术语，翻译必须沿用）

## 只允许翻译的内容（四类）
Lua 文件中的**文档文本**只出现在以下四种形式中，除此之外一律不得改动：

1. **`---` 注释块**（行首恰好三个连字符 `---` 开始的连续注释行，含 `-- ` 续行）：
   这是类/方法/字段的文档正文。翻译其中的英文散文。
   - `@section subsection {标题}` / `@section section {标题}`：翻译花括号内的标题文字，保留 `@section ... {` 和 `}` 结构。
   - `@field 名称 描述` / `@param 名称 描述` / `@return 描述`：**名称是代码标识符，原样保留**（如 `@field tail`），只翻译其后/其间的描述文字。
   - 块内的 `\label{...}` 保持 ID 原样；`|...|` 内标识符原样；`\ref{...}` 保持 ID 原样。
2. **`summary` 字符串**：`summary "..."` 或 `summary [[...]]` 后的内容。翻译散文。
3. **`documentation` 字符串**：`documentation [[...]]` 或 `documentation "..."` 后的内容。翻译散文；
   **其中的 `\begin{codeexample}...\end{codeexample}`、tikzpicture、\verb 等代码内容逐字保留不译**。
4. **`example` 字符串**：`example [[...]]` / `example "..."` 后的内容。**内容几乎全是 TikZ 代码，逐字保留不译**（若确有散文才译）。

## 绝对禁止（违反即回退）
- 禁止改动任何 **Lua 代码**：函数定义、`local` 声明、`require`、`return`、表结构、`declare { ... }` 块、
  `key = "..."`、`type = "..."`、`initial = "..."`、`documentation_in = "..."` 等字段值、
  `key "..."` 的键名、算法名、选项名 —— 全部原样。
- 禁止改动 `--`（两个连字符）普通注释和 `--[[ ... ]]` 块（如 `-- Imports`、版权头、`-- @release $Header$`）。
- 禁止改动字符串定界符：`[[`/`]]`、`[=[`/`]=]`、`"` 必须一一对应原样闭合。
- 禁止改动 Lua 转义：`\\`、`\"`、`\n` 等原样；在 `"..."` 引号串内翻译时只替换英文单词本身。
- 禁止改动 LaTeX 命令本身：`\emph{...}`、`\meta{...}`、`\tikzname\`、`\pgfname\`、`\begin{...}` 等命令名保留；
  其中**作为散文的参数内容可译**（如 `\emph{设置}`、`\meta{节点名}`）。
- 禁止改动 `|...|` 内的标识符（如 |Arc|、|desired at|、|path|）。
- 禁止改动文件编码方式以外的行结构：不要合并/拆分行、不要删空行、不要动缩进。

## 汉字与 LaTeX 控制词相邻的规则（沿用规范第 11 条精神）
LuaTeX 下汉字是字母类字符（catcode 11）。译文里 LaTeX 控制词（\pgfname、\tikzname、\TeX、\LaTeX、
\emph 等）后若**直接跟汉字或全角标点（，。、（）等）**，会被并入命令名导致 Undefined control sequence。
处理：
- 控制词后原本有 `\ `（反斜杠+空格）或空格的，保留；
- 控制词后直接跟汉字：补 `{}`（如 `\pgfname{}和`）或保留空格；
- 控制词后跟全角标点：删除紧跟的终止反斜杠（如 `\pgfname\，` → `\pgfname，`）或同样补 `{}`。
- 在 Lua 文档字符串里这些规则同样成立（内容会被渲染进手册）。

## 交付要求
1. **逐文件翻译**，直接覆写原文件；保存为 **UTF-8 无 BOM**。
2. 每个文件翻译后立即做 **Lua 语法校验**（必须全部通过，这是硬门槛）：
   ```
   & 'C:\texlive\2026\bin\windows\texlua.exe' 'F:\pgf\_lua_check_syntax.lua' <绝对路径>
   ```
   说明：本机 texlua 不支持 `-e` 内联形式（会把代码串当脚本文件报错），必须用上述共享校验脚本
   （F:\pgf\_lua_check_syntax.lua，内部就是 loadfile 语法检查，输出 OK 或 SYNTAX ERROR，失败退出码 1）。
   若报语法错误：对照备份 `F:\pgf\_lua_orig_backup\` 修复（先用备份恢复该文件再重译），
   **绝不带着语法错误交付**。
3. 自检清单：定界符配对（[[ ]] / " "）、`\label` 原样、`|...|` 标识符原样、LaTeX 命令名原样、
   `key`/`type` 等字段原样、代码块逐字未动、UTF-8 无 BOM（可用 `python -c "print(open(r'<路径>','rb').read(3))"` 检查，不得以 EF BB BF 开头）。
4. 返回报告：逐文件列出（文件名 | 是否有文档内容需要翻译 | 翻译的字符串/注释块数 | texlua 校验结果）。
   文件全部通过校验后任务才算完成；若某文件无任何文档文本（纯代码），如实标注"无文档内容，未改动"。

## 术语提示（节选，完整见 TRANSLATION-GUIDE.md）
graph drawing=图的绘制（图形绘制）、layout=布局、node=节点、edge=边、arc=弧、vertex=顶点、
algorithm=算法、digraph=有向图、syntactic digraph=句法有向图、scope=作用域、option=选项、
field=字段、method=方法、summary=摘要、documentation=文档说明、example=示例、anchor=锚点、
force=力、spring=弹簧、layered=分层、planar=平面、phylogenetic=系统发育、routing=布线、routing 边布线。

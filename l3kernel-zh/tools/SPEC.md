# l3kernel 中文版翻译规范（SPEC）

本规范对 l3kernel-zh 项目内所有 `.dtx` 文件的翻译生效。**必须严格遵守**；任何偏离都可能破坏编译或文档质量。范本：`C:\Users\jin\DoubaoWork\chats\2026-10-25\new-chat\l3kernel-zh\l3bootstrap.dtx`（种子范本）与 `C:\Users\jin\DoubaoWork\chats\2026-10-25\new-chat\l3legacy-zh.dtx`（试点范本）。

## 一、翻译范围

只翻译**文档注释**：

1. `%` 开头的注释行中的英文说明文字；
2. `\begin{documentation}` 环境内的全部说明文本；
3. `\title` / `\author` / `\section` / `\chapter` / `\part` / `\paragraph` 等标题文字；
4. `\begin{function}` / `\begin{variable}` / `\begin{syntax}` / `\begin{texnote}` / `\begin{description}` / `\begin{itemize}` 等环境里的描述文字；
5. `\item[...]` 中的说明；
6. 文件头 `\iffalse meta-comment` 段内的版权/许可证文字（URL、版本号、许可证名称 LPPL / LaTeX Project Public License 保留）。

## 二、绝不改动（逐字节保留）

- `\begin{macrocode}` 与 `\end{macrocode}` 之间的所有 TeX 代码；
- `\iffalse` 与 `\fi` 的结构行；
- `%<*driver>`、`%<*code>`、`%<@@=xxx>`、`%</driver>`、`%</code>` 等 docstrip 行；
- `\DocInput` 行；
- `\begin{verbatim}` 与 `\end{verbatim}` 之间的所有内容（**整块原样，一字不改**）；
- 所有环境 `\begin{...}` / `\end{...}` 标记；
- 所有 TeX 控制序列与参数（`\cs{...}` `\meta{...}` `\pkg{...}` `\tn{...}` `\enquote{...}` `\Arg{...}` `\texttt{...}` `|...|` `\dots{}` `\cs[no-index]{...}` `\text{...}` `\href{...}` `\footnote{...}` `^^A` `~` 等一律原样保留，只翻译其中的自然语言内容）。

## 三、行级规则（机械强制，合并器会校验）

- 文件结构、行序、命令序列完全不变；**只替换/翻译文本内容**。
- **每一行输出对应原文件的一行**：不得合并两行为一行、不得把一行拆成两行、不得增删空行。
- 每行的 `%` 前缀由合并器自动从原文件重新接上——你翻译的"内容行"**一律不含 `%` 前缀**，也不要自行添加。
- 内容行**不要添加或删除前导空格**（原内容行本身不以空格开头；缩进都在 `%` 前缀里）。
- 内容行不要以 `%` 开头（原内容不会以 `%` 开头，除非极少数 `%` 出现在内容中间如 `50\%`，照抄即可）。
- 翻译文本中不要出现单独一行 `###SEG`（这是合并器的段标记，冲突会导致解析错误）。
- 纯标记行（如 `\begin{function}[EXP]{\foo:N}`、`\begin{syntax}`、`\end{syntax}`、`\item[|...|]` 只有标记的、`\end{macro}` 等）**逐字照抄**，不要改动。
- 中文与英文在同一行时，整行合并为中文（保留行内 TeX 标记）。

## 四、参数占位说明中译

- `\Arg{name}` → `\Arg{名称}`；`\Arg{true code}` → `\Arg{真代码}`；`\Arg{false code}` → `\Arg{假代码}`；`\Arg{boolexpr}` → `\Arg{布尔表达式}`；`\Arg{package}` → `\Arg{宏包名}`；`\Arg{date}` → `\Arg{日期}`；`\Arg{version}` → `\Arg{版本}`；`\Arg{description}` → `\Arg{描述}`；其余按含义中译。
- `\meta{...}` 内容中译：`\meta{code}` → `\meta{代码}`、`\meta{name}` → `\meta{名称}`、`\meta{seq var}` → `\meta{序列变量}`、`\meta{cs}` → `\meta{控制序列}`、`\meta{token}` → `\meta{记号}`、`\meta{year}` → `\meta{年}`、`\meta{month}` → `\meta{月}`、`\meta{day}` → `\meta{日}`、`\meta{boolean expression}` → `\meta{布尔表达式}`、`\meta{type}` → `\meta{类型}`、`\meta{space token}` → `\meta{空格记号}`、`\meta{function}` → `\meta{函数}`、`\meta{scope}` → `\meta{作用域}`、`\meta{argument}` → `\meta{参数}`、`\meta{true code}` → `\meta{真代码}`、`\meta{false code}` → `\meta{假代码}`、`\meta{SVN info field}` → `\meta{SVN 信息字段}` 等。
- `\texttt{true}` / `\texttt{false}` / `\texttt{v}` 等字面量保留原文不译。

## 五、术语统一（全 63 文件一致）

- expl3 / LaTeX3 / TeX / eTeX / LaTeXe / LuaTeX / XeTeX / pdfTeX 专名保留不译。
- token list → 记号列表；argument specifier → 参数说明符；arg-spec → 参数说明符；control sequence → 控制序列；variable → 变量；function → 函数；comma list → 逗号列表；property list → 属性列表；sequence → 序列；floating point → 浮点数；integer → 整数；dimension → 维度（长度）；skip → 弹性长度；muskip → 数学弹性长度；expandable → 可展开；primitive → 原语；module → 模块；quark → 夸克常数（保留 quark 原文亦可，须全文统一）；scan mark → 扫描标记；scratch variable → 临时变量；implementation → 实现；documentation → 文档；signature → 签名；variant → 变体；category code → 字符类别码；boolean expression → 布尔表达式；regular expression → 正则表达式。

## 六、风格

简体中文、术语准确、简洁专业；不要机翻腔。保留 `\dots{}` 与 TeX 标点用法；中文句号直接用"。"。段落与行结构随原文，不重排。

---

# 子代理工作流程（每文件）

前置：`F:\l3kernel\<name>`（只读原文件）已由工具拆分为
`C:\Users\jin\DoubaoWork\chats\2026-10-25\new-chat\l3kernel-zh\work\<name>\`，
包含 `segments.json`、`doc_all.txt`、`code.sha256`。**不要再运行拆分**。

对每个文件：

1. **读** `work\<name>\doc_all.txt`（超过 2000 行时分段读）。格式：
   `===== L3ZH DOC SEGMENT 0003 (7 lines) =====` 头之后是该段的 N 个内容行
   （无 `%` 前缀）。每个段都要翻译。
2. **译**：按本规范把每段内容行逐行译成简体中文（1:1 行映射）。
3. **写**：把译文按段写入 `work\<name>\` 下的部分文件 `C001.txt`、`C002.txt`…（文件名模式 `C*.txt`，合并器按字典序读取），格式：
   ```
   ###SEG 0003###
   译文第 1 行
   译文第 2 行
   ...
   ###SEG 0004###
   ...
   ```
   一个部分文件可含多个段；文件很长时可分成多个部分文件。**每段只能出现一次**。
4. **合并**：
   `python C:\Users\jin\DoubaoWork\chats\2026-10-25\new-chat\l3kernel-zh\tools\l3merge.py <work\<name>> C:\Users\jin\DoubaoWork\chats\2026-10-25\new-chat\l3kernel-zh\<name>`
   输出必须出现 `MERGED OK` 且 `code sha256 match: True`。
   - HARD ERRORS（段缺失/行数不符/环境名变化/内容行以 % 开头）→ 用 Edit 修正对应段后重新合并。
   - WARNINGS（命令多重集差异，如某段丢了 `\cs{...}` 或 `\begin{...}`）→ 检查该段译文，恢复被改动/丢失的 TeX 命令后重新合并，直到无警告或确认合法。
5. **自查记录**：合并结果写入你的最终汇报（每文件一行：段数、合并 OK、警告处理）。
6. **禁止**：修改 `F:\l3kernel` 原文件；修改其他分片负责的文件；运行编译。

## 常用路径

- 工具：`C:\Users\jin\DoubaoWork\chats\2026-10-25\new-chat\l3kernel-zh\tools\`
- 输出目录：`C:\Users\jin\DoubaoWork\chats\2026-10-25\new-chat\l3kernel-zh\`
- 原文目录：`F:\l3kernel\`
- 种子范本：`C:\Users\jin\DoubaoWork\chats\2026-10-25\new-chat\l3kernel-zh\l3bootstrap.dtx`
- 试点范本：`C:\Users\jin\DoubaoWork\chats\2026-10-25\new-chat\l3legacy-zh.dtx`

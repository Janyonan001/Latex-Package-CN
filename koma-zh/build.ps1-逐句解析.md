# `build.ps1` 逐句解析

- **对象**：`F:\koma-script\koma-zh\build.ps1`（163 行，5 907 字节）
- **作用**：一条命令跑完 KOMA-Script 中文手册 `scrguide-zh` 的完整编译链——3 遍 `xelatex`、`bibtex`、`makeindex`、Python 拆分多索引，最后校验 PDF。
- **外部依赖**：TeX Live（`xelatex.exe` / `bibtex.exe` / `makeindex.exe`）、Python 3、同目录的 `scrguide.ist` 与 `split_index.py`、主文档 `scrguide-zh.tex`。
- **兼容性**：未使用 PowerShell 7 专属语法（无 `&&`、无三元 `?:`、无 `??`），PowerShell 5.1 也能跑。

---

## 一、整体结构

| 区段 | 行号 | 内容 |
|---|---|---|
| 帮助注释块 | 1–50 | `#< ... #>` 的 comment-based help |
| 参数声明 | 52–56 | `[CmdletBinding()]` + `param()` |
| 运行时基线 | 58–63 | 错误策略、切到脚本目录 |
| 环境探测 | 65–108 | TeX Live 路径、三个工具、Python 3 |
| 步骤封装 | 110–124 | `Invoke-Step` 函数 |
| 编译链 | 126–142 | 6 个步骤依次执行 |
| 可选清理 | 144–151 | `-Clean` 时删纯辅助文件 |
| 收尾 | 153–162 | 检查 PDF、输出结果、设置退出码 |

执行顺序：

```
xelatex #1 ──> bibtex ──> makeindex ──> split_index.py ──> xelatex #2 ──> xelatex #3 ──> [清理] ──> 检查 PDF
  非致命        致命        致命            致命              非致命          非致命
```

---

## 二、逐句解析

### 2.1 帮助注释块（L1–L50）

**L1 `<#` … L50 `#>`**
PowerShell 的块注释语法，同时是脚本的「基于注释的帮助」（comment-based help）。只要这段出现在脚本开头（本脚本正是在顶部，`param` 之前），就能被 `Get-Help .\build.ps1 -Full` 读取。里面的 `.SYNOPSIS`、`.DESCRIPTION` 等是帮助段关键字，不是普通注释。

**L2–L3 `.SYNOPSIS` / 正文**
一句话概述，`Get-Help` 时显示在名称下方。

**L5–L31 `.DESCRIPTION`**
多行详细说明。除了描述流程，还写了三条**原理性说明**，这是脚本最有价值的部分：

- L8–L13 六步链路：第 1 遍生成 `.aux`/`.idx`，`bibtex` 出 `.bbl`，`makeindex` 出主索引，`split_index.py` 拆 7 份，第 2、3 遍收敛目录/交叉引用/索引页码。
- L16–L26 拆分机制：`makeindex` 汇总所有 `\index` 到主索引 `scrguide-zh.ind`；每个条目里带 `\UseIndex{<target>}` 标记分组，Python 按标记分流到 `gen`（一般）、`cmd`（命令/环境/变量）、`len`（长度与计数器）、`elm`（可调整字体的元素）、`fil`（文件/文档类/宏包）、`opt`（类与宏包选项）、`hok`（Do-钩子）七类；无标记的条目归 `gen`。
- L27–L31 关键约束：`scrguide.cls` 用 `\IfFileExists{<job>-gen.ind}` 作为**多索引模式的开关**——`scrguide-zh-gen.ind` 存在才排 7 个分索引，否则退回「单索引 + 双写」，会出现分类标签重复。所以**8 个 `.ind`（主索引 + 7 分索引）不是垃圾文件**，不能随手删；而且必须「先 `makeindex` 再拆分」，顺序颠倒会得到空分索引。

**L33–L34 `.PARAMETER JobName`**
参数说明段。`.PARAMETER` 后面的名字必须与 `param()` 中的参数名**完全一致**，`Get-Help` 才会把文字挂到该参数上；写错名字不会报错，只是这段说明不显示。

**L36–L38 `.PARAMETER Clean`**
说明 `-Clean` 会删 `aux/out/toc/lof/lot/glo/idx/ilg/blg/log` 十类，保留 `.ind`、`.bbl`、`.pdf` 与源文件；默认不清理，便于排错。

**L40–L42 `.EXAMPLE`**
示例段，两行示例会被 `Get-Help` 排版成样例块。

**L44–L49 `.NOTES`**
补充依赖与执行策略问题。这里给的两条命令都是**临时绕过**，不修改系统策略：
`Set-ExecutionPolicy -Scope Process Bypass`（只对当前窗口生效，关掉即恢复）、
`powershell -ExecutionPolicy Bypass -File .\build.ps1`（只对这次调用生效）。

---

### 2.2 参数声明（L52–L56）

**L52 `[CmdletBinding()]`**
把脚本升级为「高级脚本」（advanced script）。带来三件事：(1) 可使用 `-Verbose`/`-Debug`/`-ErrorAction` 等通用参数；(2) 参数绑定按 cmdlet 规则进行（位置参数按声明顺序、类型自动转换）；(3) `Write-Verbose` 等按通用参数生效。它必须写在 `param` 之前紧邻位置。

**L53–L56 `param(...)`**
参数块。两个参数：

**L54 `[string]$JobName = "scrguide-zh"`**
主文档名（不含扩展名），默认 `scrguide-zh`。后面拼成 `scrguide-zh.tex`、`scrguide-zh.aux`、`scrguide-zh.pdf`。

**L55 `[switch]$Clean`**
开关型参数，默认 `$false`；命令行只写 `-Clean` 即为真，不需要赋值。`switch` 的布尔语义让 L145 的 `if ($Clean)` 直接可用。

---

### 2.3 运行时基线（L58–L63）

**L58 `$ErrorActionPreference = "Stop"`**
把「非终止错误」升级为终止错误。典型受益者是 `Get-ChildItem`、`Remove-Item`、`Get-Item` 这类 cmdlet：找不到文件、文件被占用，默认只会往错误流写一条红字然后继续，现在会直接中断脚本。

**它管不到原生命令**：`xelatex` 返回退出码 1 不会抛出异常，也不会触发这个策略——这正是 L118 必须手工检查 `$LASTEXITCODE` 的原因。理解这一点，才能理解 `Invoke-Step` 为什么长那样。

该变量在脚本作用域，`Invoke-Step` 函数与脚本块作为子作用域继承它。

**L61 `$WorkDir = $PSScriptRoot`**
`$PSScriptRoot`（PS 3+）是脚本自身所在目录的绝对路径。用它而不写死路径，脚本就能整体搬家。

**L62 `if (-not $WorkDir) { $WorkDir = Split-Path -Parent $MyInvocation.MyCommand.Path }`**
兜底分支：极少数宿主/调用方式下 `$PSScriptRoot` 为空（例如由 `Invoke-Expression` 拼接字符串执行、或某些旧宿主）。空字符串在布尔上下文为假，所以 `-not $WorkDir` 成立，此时退回用 `$MyInvocation.MyCommand.Path`（脚本完整路径）取父目录。

**L63 `Set-Location $WorkDir`**
切到脚本目录，保证后面所有相对引用（`$JobName.tex`、`scrguide.ist`、`split_index.py`、`*.aux` 清理、`$JobName.log`）都落在项目目录里。

**副作用**：脚本与调用者同进程，`Set-Location` 改的是宿主进程的当前目录，**脚本结束后不会自动恢复**。同理 L73 对 `$env:PATH` 的改动也会留在当前会话里。

---

### 2.4 TeX Live 探测（L65–L83）

**L66–L70 `$texCandidates = @(...)`**
三个候选目录，顺序 2026 → 2025 → 2024，即**优先最新版本**。

**L71 `foreach ($d in $texCandidates)`**
遍历候选目录，一旦命中就 `break`（L74），因此只会加入最优先的那个。

**L72 `if (Test-Path (Join-Path $d "xelatex.exe"))`**
`Join-Path` 拼出 `<目录>\xelatex.exe`；`Test-Path` 只判断**该文件存在**，不校验版本、架构（32/64 位）、也不校验是否为可用安装——够用即可，属于「探测」而非「验证」。

**L73 `$env:PATH = "$d;$env:PATH"`**
把该 bin 目录**前置**到进程 PATH（Windows 用 `;` 分隔）。前置的好处是即使系统 PATH 里另有一个旧版 TeX，也优先用这个。若 PATH 里本来就有 TeX，这段探测没命中也不影响，后面 `Get-Command` 仍能找到。

**L74 `break`**
命中即停，避免把 2025、2024 的 bin 目录也塞进 PATH 造成混乱。

**L78 `foreach ($tool in @("xelatex", "bibtex", "makeindex"))`**
检查三个必备工具。注意这里用的是**短名**，由 `Get-Command` 在 PATH 中解析成 `.exe`。

**L79 `if (-not (Get-Command $tool -ErrorAction SilentlyContinue))`**
`Get-Command` 在 PATH 里查命令。`-ErrorAction SilentlyContinue` 是刻意压制 PowerShell 自己的英文异常，好让下一行给出中文提示——这里反对「沉默失败」，只是把报错交给自己写。

**L80 `Write-Error "未找到 $tool：..."`**
在 `$ErrorActionPreference = "Stop"` 下，`Write-Error` **本身就是终止错误**，脚本立即结束。

**L81 `exit 1`**
保险出口：只有在 `$ErrorActionPreference` 被外部改成 `Continue`（例如用户在调用前手动设置）时才会执行到。正常配置下它不可达——不算 bug，但读代码时容易误以为有两条出口（见问题 8）。

---

### 2.5 Python 3 探测（L85–L108）

**L86 `$pythonCmd = $null`**
用一个「命令 + 前置参数」的数组承载调用方式：`@("python")`、`@("py","-3")` 或 `@("<绝对路径>\python.exe")`。设计意图是统一后面 `& $pythonCmd split_index.py` 的写法（但这个写法本身有缺陷，见问题 1）。

**L87–L89 `if (Get-Command python ...) { $pythonCmd = @("python") }`**
PATH 里有 `python` 就用它。注意 Windows 上 `python` 可能是 Microsoft Store 的**应用执行别名**（运行会弹商店或直接失败），脚本没有区分这一点。

**L90–L92 `elseif (Get-Command py ...) { $pythonCmd = @("py", "-3") }`**
退回官方启动器 `py`，加 `-3` 强制选中 3.x，避开系统里可能存在的 Python 2。

**L93–L104 `else { ... }`**
两级都失败时，用通配符扫常见安装目录。

**L94–L99 `$pyGlobs = @(...)`**
四个模式：用户级安装 `%LOCALAPPDATA%\Programs\Python\*\python.exe`、`C:\Python*\python.exe`、`C:\Program Files\Python*\python.exe`、`C:\Program Files (x86)\Python*\python.exe`。

**L100 `foreach ($g in $pyGlobs)`**
逐个模式尝试，命中即 `break`（L103）。

**L101 `$found = Get-ChildItem -Path $g -ErrorAction SilentlyContinue | Select-Object -First 1`**
这里必须用 `-Path`（而不是 `-LiteralPath`），因为要靠它展开 `*` 通配。`-ErrorAction SilentlyContinue` 让「该目录不存在」不报错。`Select-Object -First 1` 取枚举到的**第一个**——`Get-ChildItem` 按名称排序，不是按版本，多版本共存时可能拿到旧版（问题 6）。

**L102 `if ($found) { $pythonCmd = @($found.FullName); break }`**
`@(...)` 保证即使只有一个元素也仍是数组，与其它两个分支的类型保持一致。

**L105–L107 `if (-not $pythonCmd) { Write-Error ... }`**
三路全失败时的明确报错，说明是「拆分索引」这一步需要 Python，便于定位。

**L108 `exit 1`**
与 L81 同理，正常不可达。

---

### 2.6 `Invoke-Step` 函数（L110–L124）

**L110 `function Invoke-Step {`**
把「打印标题 → 执行 → 检查退出码 → 按需中断」这套重复动作收成一处。

**L111–L115 `param([string]$Title, [scriptblock]$Action, [switch]$Fatal)`**
三个参数：

- `$Title`：中文步骤名，用于横幅与警告。
- `$Action`：`[scriptblock]`，即 `{ ... }` 包裹的命令体，延后到函数内部执行——这样退出码检查能包住实际命令。
- `$Fatal`：开关，只对关键步骤传 `-Fatal`。

**L116 `Write-Host "`n==== $Title ====" -ForegroundColor Cyan`**
反引号 `` `n `` 是 PowerShell 的换行转义（不是 `\n`）；双引号内的 `$Title` 会插值。用 `Write-Host` 而非 `Write-Output` 是有意的：它直接写宿主，**不进入管道**，所以调用处的 `| Out-Null` 吞不掉进度横幅。青色便于在长日志里定位步骤边界。

**L117 `& $Action`**
调用操作符执行脚本块。脚本块在**子作用域**运行，因此能读到父作用域的 `$JobName`、`$pythonCmd` 等变量；但脚本块内新定义的变量不会回传给函数。

**L118 `$code = $LASTEXITCODE`**
`$LASTEXITCODE` 是自动变量，**只记录最近一次原生命令（.exe/.bat）的退出码**。本脚本六步全是外部程序，所以这里取值可靠。

反过来要注意：如果某步改成纯 PowerShell 命令，读到的会是上一次的陈旧值，甚至 `$null`（`$null -ne 0` 为真，会误报警告）。

**L119 `if ($code -ne 0)`**
非零即视为异常。这里把「LaTeX 的警告型非零」也归入异常，但**只警告不中断**（除非 `-Fatal`），因为后续步骤仍可能把问题修好。

**L120 `Write-Warning "$Title 退出码 $code（详见对应 .log）。"`**
黄色警告写入 warning 流。它不受 `$ErrorActionPreference = "Stop"` 影响（警告不是错误），所以不会打断流程。

**L121 `if ($Fatal) { exit $code }`**
关键步骤失败时带**原始退出码**退出，保持调用方（CI 脚本、批处理）能用 `%ERRORLEVEL%` 区分失败类型。

**L123 `return $code`**
把退出码放到输出流。设计上允许调用方收集各步返回值，但本脚本**六处调用都加了** `| Out-Null`（L127/130/133/136/139/142），实际未使用——保留接口而已。

**L124 `}`**

---

### 2.7 六个编译步骤（L126–L142）

每步都是 `Invoke-Step "<标题>" { <命令> } [-Fatal] | Out-Null`：标题是第一个位置参数，脚本块是第二个；`| Out-Null` 丢弃 `return $code`。

**L126 注释：「非致命断行告警也会返回 1，不中断」**
这句注释是整条链路最重要的设计说明：LaTeX 对 overfull box、未定义引用、缺字等「可继续的问题」也返回 1，若当致命错误处理，正常文档几乎永远跑不完。代价是**真正的致命错误（如缺宏包、语法错到无法恢复）同样不会中断**——脚本靠最后的 PDF 检查兜底，而这个兜底本身不可靠（问题 2）。

**L127 `Invoke-Step "xelatex 第 1 轮" { xelatex -interaction=nonstopmode "$JobName.tex" } | Out-Null`**
第 1 遍：`nonstopmode` 让 LaTeX 遇错不等待输入、尽量继续排版并把错误写进 `.log`，这是脚本化编译的标准选项（对应 `-halt-on-error` 的反面）。`"$JobName.tex"` 用双引号插值补扩展名。产物：`.aux`、`.idx`、`.toc`、`.out`（`.log` 一直有）。不加 `-Fatal`：见 L126。

**L129 注释：文献缺失属于致命问题**
`bibtex` 失败意味着 `.bbl` 没生成，正文全部 `\cite` 变成 `[?]`，这是结构性的失败，不该继续。

**L130 `Invoke-Step "bibtex" { bibtex $JobName } -Fatal | Out-Null`**
`bibtex` 读 `<jobname>.aux` 里的 `\bibdata`/`\bibstyle`，输出 `<jobname>.bbl` 与 `.blg` 日志。注意传的是**不带扩展名**的 jobname，与 `xelatex` 那行不同。

**L132 注释：makeindex 生成主索引**
**L133 `Invoke-Step "makeindex" { makeindex -s scrguide.ist $JobName } -Fatal | Out-Null`**
`-s scrguide.ist` 指定 KOMA 的索引样式（其中定义了 `\indexsection` 等定制命令）；输入 `<jobname>.idx`，输出 `<jobname>.ind` 与 `.ilg`。同样传裸 jobname。

顺带一提：经典 `makeindex` 按单字节处理，UTF-8 中文排序键会让分组标题变成非法字节（如 `\indexsection{\xe4}`），排出来是乱码方块——这正是 `split_index.py` 里 `sanitize_sections()` 要清洗的对象，与本脚本无关但属于同一条链的背景知识。

**L136 `Invoke-Step "拆分索引 split_index.py" { & $pythonCmd split_index.py } -Fatal | Out-Null`**
把主索引拆成 7 个分索引（`gen/cmd/len/elm/fil/opt/hok`），是第 2 遍能进入多索引模式的前提。

两个要点：

1. **没有把 `$JobName` 传进去**。`split_index.py` 内部写死了输入 `scrguide-zh.ind`、输出 `scrguide-zh-<target>.ind`（实测其 `BASE`/`SRC` 常量）。所以 `-JobName` 只影响 TeX 那半条链，索引拆分永远针对 `scrguide-zh`（问题 3）。
2. **`& $pythonCmd` 这一写法只在「单元素数组」下成立**。实测 `& @("python","-c","print(1)")` 会报
   `The term 'python -c print(1)' is not recognized ...`——
   因为 PowerShell 把数组按空格拼成一个字符串当成单个命令名，而不是「首元素为命令、其余为参数」。也就是说 `@("python")`、`@("<绝对路径>")` 两个分支能用，`@("py","-3")` 分支必然失败（问题 1）。

**L139 `Invoke-Step "xelatex 第 2 轮" { ... } | Out-Null`**
此刻 `$JobName-gen.ind` 已存在，`\IfFileExists` 判定通过，7 个分索引真正排进 PDF；`.toc` 也开始生效。不加 `-Fatal` 同理。

**L142 `Invoke-Step "xelatex 第 3 轮" { ... } | Out-Null`**
多索引插入会改变页码，索引页码与交叉引用需要再收敛一轮。3 遍是这类「索引 + 目录 + 交叉引用」文档的常见下限。

---

### 2.8 可选清理（L144–L151）

**L145 `if ($Clean) {`**
只有显式 `-Clean` 才进入。默认不清理，保留证据便于排错——这是好默认。

**L146 `$auxExt = @("aux", "out", "toc", "lof", "lot", "glo", "idx", "ilg", "blg", "log")`**
「纯辅助」扩展名白名单。**刻意不含** `ind` 与 `bbl`：`ind` 是多索引模式开关（删了会退回单索引并出现分类标签重复），`bbl` 删了下次还得重跑 `bibtex`。

**L147 `foreach ($e in $auxExt)`**
逐个扩展名清理。

**L148 `Get-ChildItem -File -Filter ("*." + $e) | Remove-Item -Force`**
- `-File`：只列文件，排除目录（PS 3+）。
- `-Filter`：交给文件系统提供者做快速通配，比 `-Include` 快，且这里的模式 `*.aux` 不含路径通配问题；用字符串拼接构造 `"*." + $e`。
- 作用范围是**当前目录**（已被 L63 切到脚本目录），不递归，不会误删 `F:\` 其它工程的 `.aux`。
- `Remove-Item -Force`：处理只读/隐藏属性，不弹确认。
- 风险：若某个文件被编辑器/PDF 阅读器占用，`Remove-Item` 失败 → `$ErrorActionPreference = "Stop"` 会把**清理失败升级为终止错误**，脚本在最后一步抛异常（问题 5 的另一面）。

**L150 `Write-Host "`n已清理纯辅助文件（保留 ind / bbl / pdf / 源文件）。" -ForegroundColor Green`**
绿色成功提示，与横幅同色系区分「步骤」与「结果」。

---

### 2.9 收尾（L153–L162）

**L153 `$pdf = Join-Path $WorkDir "$JobName.pdf"`**
用绝对路径拼 PDF，避免受当前目录影响（虽然 L63 已切换过，这里再保证一次幂等）。

**L154 `if (Test-Path $pdf)`**
只判断「文件存在」。

**这是全链最薄弱的一环**：它不判断 PDF 是不是**这次**生成的。只要目录里有旧 PDF，即使第 2、3 遍彻底失败，脚本照样走成功分支（问题 2）。实测该目录已有 `scrguide-zh.pdf`（约 3.40 MB）和两份历史备份，这种「旧文件掩盖失败」的条件已经具备。

**L155 `$sz = (Get-Item $pdf).Length`**
取字节数。

**L156 `Write-Host ("`n完成：{0}  ({1:N0}  字节)" -f $pdf, $sz) -ForegroundColor Green`**
`-f` 是格式化运算符：`{0}` 填路径，`{1:N0}` 填带千位分隔符的整数（`N0` = 定点、0 位小数、用本地区千位分隔符）。注意 `-f` 右侧要传**数组** `$pdf, $sz`，逗号在这里是数组构造而非参数分隔。

**L157 `exit 0`**
成功退出码。若把本脚本**点号引入**（`. .\build.ps1`）执行，`exit` 会连同当前会话一起结束（窗口关闭）；直接 `.\build.ps1` 或 `powershell -File` 则只结束脚本。

**L159–L161 `else { Write-Warning "未生成 PDF，请查看编译日志。"; exit 1 }`**
失败分支：警告 + 退出码 1。提示指向日志，但若加了 `-Clean`，日志已在 L148 被删掉——这两个设计互相打架（问题 5）。

---

## 三、语法与变量速查

| 写法 | 含义 | 出现在 |
|---|---|---|
| `[CmdletBinding()]` | 升级为高级脚本，启用通用参数 | L52 |
| `[switch]$Clean` | 布尔开关参数 | L55 |
| `$ErrorActionPreference = "Stop"` | 非终止错误升级为终止错误（不影响外部程序退出码） | L58 |
| `$PSScriptRoot` | 脚本所在目录 | L61 |
| `$MyInvocation.MyCommand.Path` | 当前脚本/命令的完整路径 | L62 |
| `Test-Path` | 判断文件/目录存在 | L72, L154 |
| `Get-Command` | 在 PATH 中解析命令 | L79, L87, L90 |
| `$LASTEXITCODE` | 最近一次原生命令的退出码 | L118 |
| `& $Action` | 调用操作符执行脚本块 | L117, L136 |
| `"..." -f a, b` | 格式化运算符 | L156 |
| `{1:N0}` | 定点整数 + 千位分隔 | L156 |
| `` `n `` | PowerShell 换行转义 | L116, L150, L156 |
| `Write-Host -ForegroundColor` | 直接写宿主，不入管道 | L116, L150, L156 |

---

## 四、与目录现状的实测对照

| 事实 | 值 |
|---|---|
| `scrguide-zh.tex` | 990 字节，是个「壳」：`\documentclass[english]{scrguide}` + `xeCJK` 设置 + `\input{scrguide-body.tex}`，正文分册另有 20 余个 `*-zh.tex` |
| `split_index.py` | 3 272 字节，`SRC = scrguide-zh.ind` 写死，`TARGETS = gen/cmd/len/elm/fil/opt/hok` |
| `scrguide.ist` | 1 787 字节，存在 |
| 当前 `.ind` 文件数 | **0**（多索引模式当前处于关闭状态；跑一次本脚本会生成 8 个） |
| 现有 `scrguide-zh.pdf` | 3 402 851 字节，另有 2 份历史备份 |

---

## 五、问题清单与补丁

按严重程度排列，均已对照源码与实际运行验证。

### 问题 1（高）`& $pythonCmd` 在 `py -3` 分支必然失败

- **现象**：当 PATH 里没有 `python`、只有 `py` 启动器时，`$pythonCmd = @("py","-3")`，L136 实际执行的是命令名 `py -3`（数组被空格拼成单个字符串）。
- **实测**：`& @("python","-c","print(1)")` → `The term 'python -c print(1)' is not recognized as a name of a cmdlet, function, script file, or executable program.`
- **后果**：脚本在这一步以终止错误结束，索引永远拆不出来；报错信息还指向一个「长得很奇怪」的程序名，很难第一眼看出根因。
- **补丁**：把「程序」与「前置参数」分开，用 splatting 传参。

```powershell
# 探测阶段（替换 L86–L108 里的赋值）
$pythonCmd = @("python")          # 或 @("py","-3") 或 @($found.FullName)

# 调用前拆开
$pyExe  = $pythonCmd[0]
$pyArgs = @($pythonCmd | Select-Object -Skip 1)

# 拆分步骤（替换 L136）
Invoke-Step "拆分索引 split_index.py" { & $pyExe @pyArgs split_index.py } -Fatal | Out-Null
```

`@pyArgs` 是 splatting，把数组展开成独立参数，`& $pyExe` 则是正确的单一命令名。这样三个探测分支行为一致。

### 问题 2（高）旧 PDF 会掩盖编译失败

- **现象**：L154 只判断文件存在；L127/139/142 三步都不 `-Fatal`。第 2、3 遍即使报致命错误，只要旧的 `scrguide-zh.pdf` 还在，脚本就打印「完成」并 `exit 0`。
- **加重因素**：目录里已有 3.4 MB 的旧 PDF，且脚本从不删除它。
- **补丁**：编译前删旧 PDF + 用日志里的 `!` 致命错误做闸门。

```powershell
# L126 之前：先删旧 PDF，让 L154 的「存在即成功」成立
$pdf = Join-Path $WorkDir "$JobName.pdf"
if (Test-Path -LiteralPath $pdf) { Remove-Item -LiteralPath $pdf -Force }

# 六步之后、L153 之前：检查日志是否出现致命错误（'^! ' 是 LaTeX 致命错误的行首标记）
if (Test-Path -LiteralPath "$JobName.log") {
    if (Select-String -LiteralPath "$JobName.log" -Pattern '^! ' -Quiet) {
        Write-Warning "日志中出现致命错误（行首 '! '），请查看 $JobName.log。"
        exit 1
    }
}
```

删除旧 PDF 后，L154 的「存在即成功」才真正等价于「本次编译成功」；日志闸门则补上「产出了半截 PDF 但仍有致命错误」的情况。

### 问题 3（中）`-JobName` 不传递给 `split_index.py`

- **现象**：脚本把 `$JobName` 用在 TeX 命令上，但 L136 调用 Python 时不带参数；`split_index.py` 内部写死 `scrguide-zh.ind`。
- **后果**：`.\build.ps1 -JobName test` 会编译 `test.tex`，却去拆 `scrguide-zh.ind`，得到错位的分索引（或直接因文件不存在而失败）。
- **补丁**（两侧一起改）：

```powershell
# build.ps1 L136
Invoke-Step "拆分索引 split_index.py" { & $pyExe @pyArgs split_index.py $JobName } -Fatal | Out-Null
```

```python
# split_index.py 顶部
import sys
JOB = sys.argv[1] if len(sys.argv) > 1 else "scrguide-zh"
SRC = os.path.join(BASE, JOB + ".ind")
# 输出文件名同样改用 JOB + "-" + t + ".ind"
```

不改 Python 也可以：在脚本里遇到 `-JobName` 非默认值时**直接警告说明索引拆分仍按 scrguide-zh**，避免静默错位。

### 问题 4（中）对调用者会话的副作用

- **现象**：L63 `Set-Location` 与 L73 `$env:PATH` 修改的是**宿主进程**状态，脚本结束后不恢复。
- **后果**：连续运行两次会把同一 TeX bin 目录反复前置，PATH 越来越长；交互式窗口里跑完脚本，当前目录被悄悄换到项目目录。
- **补丁**：保存并恢复，或至少提示。

```powershell
$oldLocation = (Get-Location).Path
$oldPath     = $env:PATH
try {
    # …原有主体…
} finally {
    Set-Location -LiteralPath $oldLocation
    $env:PATH = $oldPath
}
```

若不想改结构，至少在 L73 前置路径前判重：`if ($env:PATH -notlike "$d;*") { $env:PATH = "$d;$env:PATH" }`。

### 问题 5（中）`-Clean` 删掉日志，失败后无证据

- **现象**：L146 的清单含 `log`；L160 失败时却提示「请查看编译日志」。
- **后果**：`.\build.ps1 -Clean` 失败时，最该看的 `.log` 恰好被删了（清理发生在检查之前）。
- **补丁**：只在成功时清理，或保留最后一次日志。

```powershell
if ($Clean -and (Test-Path -LiteralPath $pdf)) {
    # 先把这次 log 改名保留，再清理
    if (Test-Path -LiteralPath "$JobName.log") {
        Copy-Item -LiteralPath "$JobName.log" -Destination "$JobName.last.log" -Force
    }
    ...
}
```

并把 `last.log` 从清理清单里排除。

### 问题 6（低）Python 通配分支可能选到旧版本

- **现象**：L101 `Select-Object -First 1` 取的是名称排序的第一个，`C:\Python39` 会排在 `C:\Python313` 之前（字符串比较，`3` < `9` 不成立，但 `3.1` 与 `3.9` 的次序取决于目录命名）。
- **后果**：多版本共存时可能调用到很旧的解释器。本项目的 `split_index.py` 只用 `re`/`os`，几乎不受影响，但属于隐患。
- **补丁**：按版本或修改时间排序。

```powershell
$found = Get-ChildItem -Path $g -ErrorAction SilentlyContinue |
         Sort-Object LastWriteTime -Descending |
         Select-Object -First 1
```

### 问题 7（低）未校验 `split_index.py` 与 `scrguide.ist`

- **现象**：两者缺失时，报的是「退出码 1」或「找不到文件」，而不是「缺哪个文件」。
- **补丁**：在六步之前加一次前置检查。

```powershell
foreach ($f in @("$JobName.tex", "scrguide.ist", "split_index.py")) {
    if (-not (Test-Path -LiteralPath $f)) {
        Write-Error "缺少必需文件：$f（当前目录：$WorkDir）"
        exit 1
    }
}
```

### 问题 8（低）`Write-Error` 后的 `exit 1` 不可达

L80、L106 两处在 `$ErrorActionPreference = "Stop"` 下已经因 `Write-Error` 终止，`exit 1` 永远执行不到。功能上无害（`-File` 方式运行时未处理错误仍返回 1），但读代码时容易误判为「有两条独立出口」。要么删掉 `exit 1`，要么改成 `Write-Host ... -ForegroundColor Red; exit 1` 以保留显式退出码语义。

---

## 六、运行方式

```powershell
cd F:\koma-script\koma-zh
.\build.ps1              # 保留辅助文件，便于排错
.\build.ps1 -Clean       # 成功后清理辅助文件
```

若提示「在此系统上禁止运行脚本」，用**只对当前窗口生效**的方式绕过（不要改机器级策略）：

```powershell
Set-ExecutionPolicy -Scope Process Bypass
# 或
powershell -ExecutionPolicy Bypass -File .\build.ps1
```

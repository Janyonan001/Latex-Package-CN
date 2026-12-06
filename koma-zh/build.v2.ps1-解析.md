# `build.v2.ps1` 解析（改进版，附实测记录）



* **对象**：`F:\koma-script\koma-zh\build.v2.ps1`（368 行，16 531 字节，UTF-8 带 BOM）

* **与 v1 的关系**：编译链（xelatex → bibtex → makeindex → split\_index.py → xelatex）完全一致，产物一致；差异集中在「怎么调用外部程序」「怎么判断成功」「跑几遍」三件事上。

* **兼容性**：未使用 PowerShell 7 专属语法，5.1 也能跑；BOM 保留是为了 5.1 正确识别中文注释。

* **实证结论**：4 次真实构建，最终 `exit 0`、427 页、`! ` 错误 0 处、8 个 `.ind` 齐全、目录页码与实际索引页一一对应。



***

## 一、七处改动对照



| # | 问题             | v1 的写法                                              | v2 的写法                                                                              | 实测结果                                                                                             |
| - | -------------- | --------------------------------------------------- | ----------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------ |
| 1 | `py -3` 分支必然失败 | `& $pythonCmd split_index.py`（数组被拼成 `"py -3"` 当命令名） | 拆成 `$pythonExe` + `$pythonPre`，`Invoke-Step -Exe … -ExeArgs …`，内部 `& $Exe @ExeArgs` | 实测 `& @("python","-c","print(1)")` 报 `The term 'python -c print(1)' is not recognized`；v2 换写法后正常 |
| 2 | 旧 PDF 冒充成功     | 只判断 PDF 是否存在                                        | 记录 `$startTime`，要求 PDF 修改时间不早于它；日志分「硬性 / 可恢复」两级                                     | 旧 PDF 存在时不再误判；已用 `-Strict` 演示过失败路径                                                               |
| 3 | 缺文件时报「退出码 1」   | 无                                                   | 前置检查 `$JobName.tex` / `scrguide.ist` / `split_index.py`                             | 缺文件时直接输出文件名                                                                                      |
| 4 | `-Clean` 删掉日志  | 先清理、后检查                                             | 成功后清理，且先把 `.log` 存成 `.last.log`；`.log` 单独删                                          | 失败时日志保留                                                                                          |
| 5 | 污染调用者会话        | 直接 `Set-Location` / 改 `$env:PATH`                   | `try/finally` 恢复原目录与 PATH                                                           | 脚本结束后 shell 位置不变                                                                                 |
| 6 | 不可达的 `exit 1`  | `Write-Error` 后接 `exit 1`（EAP=Stop 下不可达）            | 统一 `Write-Host -ForegroundColor Red` + `exit 1`                                     | 输出更干净，控制流唯一                                                                                      |
| 7 | 固定 3 遍不收敛      | 固定两轮 xelatex                                        | 比较每轮 `.toc/.aux/.idx` 的 MD5，稳定即停（2–6 遍）；页码一变自动重跑 makeindex + 拆分                     | 3 遍时目录里的索引页码是 **428**（全书 427 页）；收敛后为 406/407/419/420/422/423/427，与实际标题页一致                        |



***

## 二、逐句解析

### 2.1 帮助块与参数（L1–L87）

**L1–L78&#x20;**`<# … #>`**&#x20;注释帮助**

`Get-Help .\build.v2.ps1 -Full` 会读它。`.DESCRIPTION` 里保留了 v1 的「7 个分索引原理」段（gen/cmd/len/elm/fil/opt/hok、`\IfFileExists{<job>-gen.ind}` 开关、8 个 `.ind` 不能删），并在开头补了七处改动说明 —— 这样脚本自身就带有变更日志，不必另外维护文档。

**L54–L66 三个&#x20;**`.PARAMETER`

`JobName`（默认 `scrguide-zh`）、`Clean`、`Strict`。`.PARAMETER` 的名字必须与 `param()` 中的参数名逐字一致，否则 `Get-Help` 不显示该段文字。

**L80–L85&#x20;**`[CmdletBinding()]`**&#x20;+&#x20;**`param()`

`CmdletBinding` 让脚本成为「高级脚本」：支持 `-Verbose`/`-ErrorAction` 等通用参数，参数按 cmdlet 规则绑定。

`[switch]$Strict` 是新增的开关：默认只对硬性失败判定失败，加了它才「任何行首 `! ` 都算失败」。

**L87&#x20;**`$ErrorActionPreference = "Stop"`

把 cmdlet 的非终止错误升级为终止错误（例如 `Remove-Item` 遇到占用）。**它管不到原生命令**：`xelatex` 返回 1 不会抛异常 —— 所以 L113 必须手工检查 `$LASTEXITCODE`。

### 2.2 `Invoke-Step`（L93–L121）

**L93 函数定义**，把「打横幅 → 执行 → 查退出码 → 按需中断」收成一处。

**L100–L106 参数**

`$Title`（横幅文字）、`$Exe`（**单个**程序名或绝对路径）、`[string[]]$ExeArgs`（参数数组，默认空）、`[switch]$Fatal`。v1 用的是 `[scriptblock]$Action`，v2 换成「程序 + 参数」正是为了修第 1 个问题：脚本块里再出现数组形式的命令，仍会踩同一个坑。

**L109 横幅**

青色 `==== 标题 ====`。`Write-Host` 直接写宿主、不进管道，所以调用处的 `| Out-Null` 吞不掉它。

**L110 回显命令行**

深灰打印 `> 程序 参数…`。这行在排错时很值钱：日志里能直接看到每步真正执行的命令，尤其是 python 到底走的是 `python` 还是 `py -3`。

**L112&#x20;**`& $Exe @ExeArgs`

调用操作符 + splatting。`@ExeArgs` 把数组展开成独立参数，`$Exe` 始终是单值 —— 这两种语义在这里被彻底分开，不会再出现「数组被拼成一个命令名」。

**L113–L114 退出码**

`$LASTEXITCODE` 只记录最近一次原生命令的退出码。`if ($null -eq $code) { $code = 0 }` 是防御：若某步只跑 PowerShell 命令，`$LASTEXITCODE` 可能是 `$null`，而 `$null -ne 0` 为真，会误报警告。

**L116–L119 非零处理**

只 `Write-Warning`（黄色，走 warning 流，不受 `ErrorActionPreference` 影响）；`-Fatal` 时带**原始退出码** `exit $code`，方便外层批处理 / CI 区分失败类型。

**L120&#x20;**`return $code`

返回值供未来使用；当前所有调用点都 `| Out-Null`。

### 2.3 两个辅助函数（L123–L139）

**L123–L129&#x20;**`Get-LatexFatalErrors`

`Select-String -Pattern '^! '` 抓 `.log` 中行首为 `! ` 的行。为什么是「行首」：TeX 的致命错误固定以 `! ` 开头（`! Undefined control sequence.`、`! Improper discretionary list.`），而 `Overfull \hbox`、`undefined reference` 这类警告不以它开头，天然不会误判。文件不存在时返回空数组，避免调用方判空分支。

**L131–L139&#x20;**`Get-AuxFingerprint`

把若干辅助文件的 MD5 拼成一个字符串（缺失记 `MISSING`）。收敛判断全靠它：**同一份输入连编两遍，**`.toc/.aux/.idx`**&#x20;的字节内容应当完全一致**—— 不一致就是还有页码 / 引用没落定。

### 2.4 主流程基线与 finally（L145–L156，L362–L367）

**L145–L148 初始化**

`$prevLocation`、`$prevPath` 先置空，`$pdfPath` 置空，启动秒表（L148）用于最后的耗时汇报。

**L150&#x20;**`try {`**&#x20;/ L362&#x20;**`finally {`

整个构建包在 try 里，finally 负责还原：`Set-Location` 回原目录（先 `Test-Path` 防目录已不存在）、`$env:PATH` 写回。PowerShell 的 `exit` 在 try 内触发时**仍会执行 finally**，所以「失败退出」也不会留下被改动的会话状态。

**L152–L153 定位脚本目录**

`$PSScriptRoot` 为空时（少数宿主 / 调用方式）退回 `$MyInvocation.MyCommand.Path` 取父目录。

**L155–L156 记住并切换目录**

先保存 `(Get-Location).ProviderPath`，再 `Set-Location -LiteralPath $WorkDir`，保证后面所有相对引用都落在项目目录。

### 2.5 定位 TeX Live（L158–L176）

**L159–L169**

2026 → 2025 → 2024 依次探测 `bin\windows\xelatex.exe`，只判断文件存在，命中即 `break`。

**L166&#x20;**`if ($env:PATH -notlike "*$d*")` 是 v2 新增的判重：v1 无脑前置，连续运行会让同一路径在 PATH 里重复叠加。

**L171–L175 三工具检查**

`Get-Command` 在 PATH 里解析短名；找不到就红字提示并 `exit 1`。这里不再用 `Write-Error`（避免终止错误打出难看的异常堆栈）。

### 2.6 定位 Python 3（L178–L216）

**L179–L180** `$pythonExe`（单值程序）、`$pythonPre`（前置参数，只有 `py` 分支才非空）。

**L182–L191 PATH 里的 python**

**L184** 取路径：`ApplicationInfo` 的路径属性叫 `.Path`（`.Source` 对可执行文件是空的），所以先 `.Path` 再退回 `.Source`。

**L185–L186** 识别 Microsoft Store 的「应用执行别名」：路径落在 `…\WindowsApps\python*.exe` 时运行会弹商店，直接跳过并给出说明。v1 没这层判断，中招时会看到一个莫名其妙的商店窗口。

**L193–L196 py 启动器**

`$pythonExe = "py"; $pythonPre = @("-3")`。**这是修法 1 的落点**：程序与参数分开后，`py -3` 才真正成立。

**L198–L211 扫安装目录**

**L206–L208** `Get-ChildItem -Path $g`（这里必须用 `-Path`，靠它展开 `*`）→ `Sort-Object LastWriteTime -Descending` → `Select-Object -First 1`。v1 直接取名称排序第一个，多版本共存时可能拿到旧版；v2 按修改时间取最新。

**L213–L216 全失败**：红字说明「拆分索引需要 python」，`exit 1`。

### 2.7 前置检查与收敛标志探测（L218–L234）

**L219–L224**

检查 `$JobName.tex`、`scrguide.ist`、`split_index.py`，缺哪个报哪个（含当前目录），避免把「文件不存在」伪装成「退出码 1」。

**L227&#x20;**`$splitSupportsJob`

`Select-String -LiteralPath "split_index.py" -Pattern 'sys\.argv' -Quiet` → 布尔值，判断该脚本是否读命令行参数。

**L228–L230** 不支持且 `-JobName` 非默认时，明确警告「索引仍按 scrguide-zh 拆分」。这是把 v1 的静默错位改成显式提示；`-JobName` 仍受 Python 侧写死路径的限制（见第四节）。

**L232–L233**

`$pdfPath` 与 `$startTime`—— 后者是「旧 PDF 判定」的基准时刻。

### 2.8 编译链前四步（L235–L253）

**L236–L238 第 1 轮 xelatex**

`-interaction=nonstopmode`：遇错不等待输入、继续排版并把错误写进 `.log`，这是脚本化编译的标准选项。不加 `-Fatal`，因为 LaTeX 对 overfull、未定义引用也会返回 1。

**L239–L242** 第 1 轮结束后立刻扫一次日志：有 `! ` 就先警告「后续轮次可能消除」，最终以最后一轮为准（L301）。

**L245 bibtex**：读 `<job>.aux` 里的 `\bibdata`/`\bibstyle`，出 `.bbl`。缺 `.bbl` 会让全文 `\cite` 变 `[?]`，属结构性问题，所以 `-Fatal`。

**L248 makeindex**：`-s scrguide.ist` 指定 KOMA 的索引样式，读 `<job>.idx` 出主索引 `.ind`。同样 `-Fatal`。

**L251–L253 拆分索引**

`$splitArgs = $pythonPre + @("split_index.py")`，若 Python 支持 argv 再追加 `$JobName`。`-Exe $pythonExe -ExeArgs $splitArgs` 走的就是 L112 那套调用，`py -3` 分支从此可用。

### 2.9 收敛循环（L255–L285）

**L255–L257 注释**：索引页码写在 `.idx` 的 `\indexentry{…}{页码}` 里 —— 这句话解释了为什么「只多跑一遍 xelatex」不够：页码变了，`.idx` 变了，但 `.ind` 还是旧的，索引里的页码就停在老值上。必须重跑 makeindex + 拆分。

**L258–L261**

`$fpFiles = toc/aux/idx`；`$prevFp` 是整组指纹，`$prevIdx` 单独跟踪 `.idx`。

**L263&#x20;**`for ($i = 2; $i -le 6; $i++)`

最少 2 遍（多索引模式要等 `-gen.ind` 出现后才生效），最多 6 遍兜底。

**L264 执行第 i 轮**

标题动态带轮次：`"xelatex 第 $i 轮"`。

**L266–L271 收敛判定**

新指纹与上一轮一致 → `$converged = $true`，绿色提示「第 N 轮后 .toc/.aux/.idx 已稳定」，`break`。

**L273–L280 页码变动后的重排**

`$idxNow -ne $prevIdx` 说明页码变了：重跑 makeindex 生成新的主索引，再跑一次 split 得到 7 个分索引，`$prevIdx` 同步更新。这样下一轮 xelatex 读到的是新页码的索引。

**L281–L285**

更新 `$prevFp`；6 轮仍未稳定则警告「页码可能未完全收敛，请检查日志」—— 不武断失败，但明确告诉你结果可能不是终态。

### 2.10 两级错误闸门（L287–L319）

**L288–L294 硬性失败模式**

`^! Emergency stop`、`^! ==> Fatal error occurred`、`^! TeX capacity exceeded`、`^! LaTeX Error: File .*not found`、`no output PDF file produced`。这几种意味着「没有可用产出」或「文档根本读不下去」。

**L295–L300 收集硬性命中**

逐模式 `Select-String`，命中项累加到 `$hardHit`（`MatchInfo` 对象，带 `.LineNumber`/`.Line`）。

**L301 收集全部错误**（行首 `! ` 的所有行）。

**L303–L310 判定**

条件是「有硬性命中」**或**「`-Strict` 且有任何错误」。命中时打印前 5 条（行号 + 内容），红字提示去看 `.log`，`exit 1`。注意此处**不做清理**，日志留在原地。

**L312–L319 可恢复错误**

`nonstopmode` 下 TeX 吸收了错误、PDF 仍完整（本次就是 `listings` 与 xeCJK 引起的 `Improper discretionary list`）：只警告、列出前 3 条，并提示「要当失败请加 `-Strict`」。这条分级是 v2 与 v1 最大的判断差异 ——v1 完全不看日志，v2 看但不误杀。

### 2.11 可选清理（L321–L341）

**L322&#x20;**`if ($Clean)`：只有显式加 `-Clean` 才清理，且**位置在闸门之后**，因此失败时不会删日志。

**L323–L325** 先把 `.log` 复制成 `<jobname>.last.log`—— 失败重跑前还能回看上一次的错误。

**L327–L333 按扩展名清理**

清单 `aux/out/toc/lof/lot/glo/idx/ilg/blg`，**刻意不含&#x20;**`ind`**&#x20;与&#x20;**`bbl`（前者是多索引开关，后者删了要重跑 bibtex）。

`Get-ChildItem -LiteralPath $WorkDir -File -Filter ("*." + $e)`：限定目录、只列文件、提供者级通配。

每个文件 `try/catch` 单独删除：删不掉（被阅读器占用）只警告，不让清理失败拖垮整个脚本 —— 这修正了 v1「`Remove-Item` 失败 + EAP=Stop = 脚本异常退出」的隐患。

**L334–L338&#x20;**`.log`**&#x20;单独删**

因为 `*.log` 会把刚复制的 `*.last.log` 一起匹配掉，所以日志不进扩展名循环，单独删。

**L340** 绿色提示保留了哪些文件。

### 2.12 结果校验（L343–L360）

**L344–L347 文件是否存在**：不存在就红字提示看日志。

**L349–L353 时间戳校验**：`$pdfItem.LastWriteTime -lt $startTime` → 说明 PDF 是本轮开始之前就有的旧文件，直接判失败。这是「不让旧 PDF 冒充成功」的核心，且**不删旧 PDF**—— 失败时你还有上一版能看。

**L355–L359 汇总**：`.ind` 个数、字节数、耗时（`{1:N0}` 千位分隔，`{3:N1}` 一位小数）。

**L360&#x20;**`exit 0`，随后 finally 还原环境。



***

## 三、四次真实构建记录



| 次序 | 脚本状态                  | 结果               | 观察                                                                                        |
| -- | --------------------- | ---------------- | ----------------------------------------------------------------------------------------- |
| 1  | v2 早期：固定 3 遍 + 单一闸门   | `exit 1`         | 抓到 2 处 `! Improper discretionary list.`；PDF 已生成（3 415 457 字节），说明错误是可恢复的                   |
| 2  | 加两级闸门（仍固定 3 遍）        | `exit 0`         | 目录里「Do - 钩子索引」指向 **428** 页，而全书只有 **427** 页 ——3 遍不够收敛                                      |
| 3  | 改为收敛循环                | `exit 0`，第 2 轮收敛 | 427 页、3 402 852 字节；目录页码 406/407/419/420/422/423/427 与实际标题页逐一吻合                            |
| 4  | 修完 5 处 `\lstinline` 后 | `exit 0`，第 2 轮收敛 | `! `**&#x20;错误 0 处**；427 页、3 402 837 字节；真实 Overfull 仅 4 处（`lstcode` 长代码行与 `\vbox`，与改动行无关） |

耗时参考：冷启动（目录里没有 `.ind`）3 遍约 351 秒；收敛循环在一次已接近稳定的状态下 232–239 秒。这只是构建开销，与最终产物无关。



***

## 四、已知边界（未改动的部分）



1. `-JobName`**&#x20;仍受&#x20;**`split_index.py`**&#x20;限制**：该脚本把 `scrguide-zh.ind` 写死在 `BASE`/`SRC` 常量里，v2 只能检测并警告，不能替你改 Python。要真正支持改名，需要在 `split_index.py` 里改成读 `sys.argv[1]`（v2 已把参数传过去，改完即生效）。

2. `scrbase-zh.tex:119`**&#x20;的&#x20;**`\lstinline{#1}`：它不是 `|…|` 形式，当前不报错，未改动；如果它渲染不对，需要单独确认它到底想显示什么。

3. **4 处 Overfull**：均在 `lstcode` 代码块与 `\vbox`，属长代码行的固有现象，与本次改动无关。

4. **首次在新目录构建时**：第 1 轮处于单索引模式，拆出的部分分索引可能是空的（34 字节）；循环会在下一轮自动重排修复，因此不必手工干预。

5. `-Clean`**&#x20;的语义已改为「成功后才清理」**：如果你依赖「无论如何都清干净」，需要显式在失败后自己清理辅助文件。



***

## 五、使用与回滚



```
cd F:\koma-script\koma-zh
.\build.v2.ps1           # 默认：保留辅助文件
.\build.v2.ps1 -Clean    # 成功后清理，日志留在 <job>.last.log
.\build.v2.ps1 -Strict   # 任何行首 "! " 的错误都判失败
```

回滚：`build.ps1` 全程未改动，随时可用；译文回滚见 `*.backup-20261112-212142.tex`（MD5 与改动前一致）。



***

## 附：验证过程中修掉的两处文档错误

`listings` 全局开着 `breaklines` 且 `columns=fullflexible`（`scrguide.cls` L2051、L2095），断行时把空格当 glue 塞进 discretionary，而 TeX 只允许 box/kern → `! Improper discretionary list.`。四种写法的实测对比：



| 写法                              | 结果      |
| ------------------------------- | ------- |
| \`\lstinline                    | \mbox{} |
| \`\lstinline\[breaklines=false] | …       |
| \`\mbox{\lstinline              | …       |
| \`\verb                         | …       |

最终给 5 处补上 `[breaklines=false]`（2 处报错 + 3 处同款隐患），与 `scrlayer-zh.tex` 里既有的 4 处写法一致。
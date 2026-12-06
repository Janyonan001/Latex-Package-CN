<#
.SYNOPSIS
    编译 KOMA-Script 中文手册（scrguide-zh）并重建多部分索引。

.DESCRIPTION
    在脚本所在目录内按顺序执行完整编译链（与 build.ps1 完全一致）：

      1. xelatex  第 1 轮  —— 生成 .aux / .idx
      2. bibtex           —— 生成参考文献 .bbl
      3. makeindex        —— 按 scrguide.ist 生成主索引 scrguide-zh.ind
      4. split_index.py   —— 把主索引拆成 7 个分索引
      5. xelatex 第 2 轮起迭代 —— 直到 .toc/.aux/.idx 不再变化（最少 2 遍，
         最多 6 遍）；页码一变即自动重跑 makeindex + split_index.py

    相对 build.ps1 的七处改动：
      1. 外部程序统一用「程序 + 参数数组」（& $Exe @ExeArgs）调用。原版
         `& $pythonCmd split_index.py` 在 py 启动器分支会把 @("py","-3") 拼成
         单个命令名 "py -3" 而必然失败，现已修好。
      2. 不再让旧 PDF 冒充成功：记录构建开始时间，结束后要求 PDF 的修改时间
         不早于该时刻；同时读 .log 分两级判定——
           硬性失败（Emergency stop / Fatal error / TeX capacity exceeded /
           缺文件 / no output PDF produced）→ exit 1；
           nonstopmode 下被 TeX 吸收的可恢复错误（如 listings 与 xeCJK 引起的
           Improper discretionary list）→ 只警告，不阻断，PDF 视为有效。
         加 -Strict 可让任何行首 "! " 的错误都判定失败。
         不删除旧 PDF，失败时仍保留上一版可用文件。
      3. 前置检查 $JobName.tex / scrguide.ist / split_index.py，缺哪个直接报哪个。
      4. -Clean 先把 .log 备份为 <jobname>.last.log 再清理；清理只在编译成功后
         执行（原来的顺序是「先清理、后检查」，失败时恰恰把日志删掉了）。
      5. try/finally 恢复当前目录与 PATH，不再污染调用者会话。
      6. 删除 Write-Error 之后不可达的 exit 1，改用明确的红色提示 + exit。
      7. 编译到收敛：不再固定 3 遍 xelatex，而是比较每轮 .toc/.aux/.idx 的哈希，
         稳定即停；页码一变就重跑 makeindex + 拆分。索引页码写在 .idx 里，
         只跑 xelatex 不重排索引会留下旧页码（表现为目录里的索引页码大于总页数）。

    拆分索引的方法（原理）：
      - makeindex 把所有 \index 条目汇总到主索引 scrguide-zh.ind。
      - 每条目内部带 \UseIndex{<target>} 标记所属分组；split_index.py 按该标记
        把条目归入对应分索引：
            gen  一般索引
            cmd  命令、环境与变量索引
            len  长度与计数器索引
            elm  可调整字体的元素索引
            fil  文件、文档类与宏包索引
            opt  文档类与宏包选项索引
            hok  Do-钩子索引
        无标记条目默认归入 gen。
      - 类文件 scrguide.cls 用 \IfFileExists{<job>-gen.ind} 判断：存在 -gen.ind 才
        进入多索引模式（7 个分索引 + 交叉引用）；缺失则回退单索引（条目双写、
        分类标签重复）。因此 8 个 .ind（主索引 + 7 个分索引）不能当普通辅助文件删除。
      - 重新生成分索引的顺序：必须先跑 makeindex 得到主 .ind，再运行 split_index.py；
        顺序颠倒则分索引为空。

.PARAMETER JobName
    主文档文件名（不含扩展名），默认 scrguide-zh。
    注意：split_index.py 目前把 scrguide-zh 写死在其内部；除非该脚本支持
    sys.argv，否则改这里只影响 TeX 侧产物，索引仍按 scrguide-zh 拆分（会给出警告）。

.PARAMETER Clean
    编译成功且无致命错误后，删除纯辅助文件
    （aux/out/toc/lof/lot/glo/idx/ilg/blg/log），保留 .ind、.bbl、.pdf、
    <jobname>.last.log 与全部源文件。默认保留辅助文件，便于排错。

.PARAMETER Strict
    只要 .log 中出现行首 "! " 的错误就判定失败。默认只对硬性失败
    （Emergency stop / Fatal error / capacity exceeded / 缺文件 / no output PDF）判定失败。

.EXAMPLE
    .\build.v2.ps1
    .\build.v2.ps1 -Clean

.NOTES
    依赖：TeX Live（xelatex / bibtex / makeindex）与 Python 3。
    若提示“在此系统上禁止运行脚本”，可在当前窗口执行：
        Set-ExecutionPolicy -Scope Process Bypass
    或直接：
        powershell -ExecutionPolicy Bypass -File .\build.v2.ps1
#>

[CmdletBinding()]
param(
    [string]$JobName = "scrguide-zh",
    [switch]$Clean,
    [switch]$Strict
)

$ErrorActionPreference = "Stop"

# ============================================================
# 通用函数
# ============================================================

function Invoke-Step {
    <#
        执行一条外部命令并检查退出码。
        -Exe     程序名或绝对路径（单值；不会再出现数组被拼成命令名的问题）
        -ExeArgs 参数数组，可为空
        -Fatal   非零退出码时立即带原退出码结束脚本
    #>
    [CmdletBinding()]
    param(
        [Parameter(Mandatory)][string]$Title,
        [Parameter(Mandatory)][string]$Exe,
        [string[]]$ExeArgs = @(),
        [switch]$Fatal
    )

    Write-Host ""
    Write-Host "==== $Title ====" -ForegroundColor Cyan
    Write-Host ("  > {0} {1}" -f $Exe, ($ExeArgs -join ' ')) -ForegroundColor DarkGray

    & $Exe @ExeArgs
    $code = $LASTEXITCODE
    if ($null -eq $code) { $code = 0 }   # 该步若没运行原生命令，避免 $null -ne 0 误报

    if ($code -ne 0) {
        Write-Warning ("{0} 退出码 {1}（详见 {2}.log）。" -f $Title, $code, $JobName)
        if ($Fatal) { exit $code }
    }
    return $code
}

function Get-LatexFatalErrors {
    <#  返回 .log 中行首为 "! " 的行（TeX 致命错误）。
        Overfull \hbox、undefined reference 等警告不是这种形式，不会误判。 #>
    param([Parameter(Mandatory)][string]$LogPath)
    if (-not (Test-Path -LiteralPath $LogPath)) { return @() }
    return @(Select-String -LiteralPath $LogPath -Pattern '^! ')
}

function Get-AuxFingerprint {
    <#  把若干辅助文件的 MD5 拼成一个指纹，用于判断一轮编译后是否有变化。 #>
    param([string[]]$Files)
    $parts = foreach ($f in $Files) {
        if (Test-Path -LiteralPath $f) { (Get-FileHash -LiteralPath $f -Algorithm MD5).Hash }
        else { "MISSING" }
    }
    return ($parts -join "|")
}

# ============================================================
# 主流程
# ============================================================

$prevLocation = $null
$prevPath     = $env:PATH
$pdfPath      = $null
$watch        = [Diagnostics.Stopwatch]::StartNew()

try {
    # ---------- 1. 切到脚本所在目录 ----------
    $WorkDir = $PSScriptRoot
    if (-not $WorkDir) { $WorkDir = Split-Path -Parent $MyInvocation.MyCommand.Path }

    $prevLocation = (Get-Location).ProviderPath
    Set-Location -LiteralPath $WorkDir

    # ---------- 2. 定位 TeX Live ----------
    $texCandidates = @(
        "C:\texlive\2026\bin\windows",
        "C:\texlive\2025\bin\windows",
        "C:\texlive\2024\bin\windows"
    )
    foreach ($d in $texCandidates) {
        if (Test-Path -LiteralPath (Join-Path $d "xelatex.exe")) {
            if ($env:PATH -notlike "*$d*") { $env:PATH = "$d;$env:PATH" }
            break
        }
    }

    foreach ($tool in @("xelatex", "bibtex", "makeindex")) {
        if (-not (Get-Command $tool -ErrorAction SilentlyContinue)) {
            Write-Host ("错误：未找到 {0}，请安装 TeX Live 并把 bin\windows 加入 PATH。" -f $tool) -ForegroundColor Red
            exit 1
        }
    }

    # ---------- 3. 定位 Python 3 ----------
    $pythonExe = $null
    $pythonPre = @()

    $pyCmd = Get-Command python -ErrorAction SilentlyContinue
    if ($pyCmd) {
        $pyPath = if ($pyCmd.Path) { $pyCmd.Path } else { $pyCmd.Source }
        if ($pyPath -like "*\WindowsApps\python*.exe") {
            Write-Warning "PATH 中的 python 是 Microsoft Store 的应用执行别名，已跳过（运行会弹商店）。"
        }
        else {
            $pythonExe = "python"
        }
    }

    if (-not $pythonExe -and (Get-Command py -ErrorAction SilentlyContinue)) {
        $pythonExe = "py"
        $pythonPre = @("-3")
    }

    if (-not $pythonExe) {
        $pyGlobs = @(
            "$env:LOCALAPPDATA\Programs\Python\*\python.exe",
            "C:\Python*\python.exe",
            "C:\Program Files\Python*\python.exe",
            "C:\Program Files (x86)\Python*\python.exe"
        )
        foreach ($g in $pyGlobs) {
            $found = Get-ChildItem -Path $g -ErrorAction SilentlyContinue |
                     Sort-Object LastWriteTime -Descending |
                     Select-Object -First 1
            if ($found) { $pythonExe = $found.FullName; break }
        }
    }

    if (-not $pythonExe) {
        Write-Host "错误：未找到 Python 3 —— 拆分索引需要 python 运行 split_index.py，请安装后加入 PATH。" -ForegroundColor Red
        exit 1
    }

    # ---------- 4. 前置检查 ----------
    foreach ($f in @("$JobName.tex", "scrguide.ist", "split_index.py")) {
        if (-not (Test-Path -LiteralPath $f)) {
            Write-Host ("错误：缺少必需文件 {0}（目录：{1}）" -f $f, $WorkDir) -ForegroundColor Red
            exit 1
        }
    }

    # split_index.py 是否支持 argv：支持才把 $JobName 传给它，否则明确警告
    $splitSupportsJob = [bool](Select-String -LiteralPath "split_index.py" -Pattern 'sys\.argv' -Quiet)
    if (-not $splitSupportsJob -and $JobName -ne "scrguide-zh") {
        Write-Warning "split_index.py 不读取命令行参数，索引仍按 scrguide-zh 拆分；-JobName 只影响 TeX 侧产物。"
    }

    $pdfPath = Join-Path $WorkDir "$JobName.pdf"
    $startTime = Get-Date

    # ---------- 5. 编译链 ----------
    # 1) xelatex 第 1 轮：生成 .aux/.idx。
    #    LaTeX 对 overfull、未定义引用等也返回 1，故不加 -Fatal，只警告。
    Invoke-Step -Title "xelatex 第 1 轮" -Exe "xelatex" -ExeArgs @("-interaction=nonstopmode", "$JobName.tex") | Out-Null
    $p1Fatal = Get-LatexFatalErrors -LogPath "$JobName.log"
    if ($p1Fatal.Count -gt 0) {
        Write-Warning ("第 1 轮日志已有 {0} 处致命错误（后续轮次可能消除，末尾会复核）。" -f $p1Fatal.Count)
    }

    # 2) bibtex：文献条目缺失属于致命问题
    Invoke-Step -Title "bibtex" -Exe "bibtex" -ExeArgs @($JobName) -Fatal | Out-Null

    # 3) makeindex：生成主索引（-s 指定 scrguide.ist）
    Invoke-Step -Title "makeindex" -Exe "makeindex" -ExeArgs @("-s", "scrguide.ist", $JobName) -Fatal | Out-Null

    # 4) 拆分主索引为 7 个分索引
    $splitArgs = $pythonPre + @("split_index.py")
    if ($splitSupportsJob) { $splitArgs += $JobName }
    Invoke-Step -Title "拆分索引 split_index.py" -Exe $pythonExe -ExeArgs $splitArgs -Fatal | Out-Null

    # 5) 迭代编译直到 .toc/.aux/.idx 稳定（最少 2 遍，最多 6 遍）。
    #    索引页码写在 .idx 的 \indexentry{...}{页码} 里：页码一变就必须重跑
    #    makeindex + 拆分，否则索引仍指向旧页码。
    $fpFiles = @("$JobName.toc", "$JobName.aux", "$JobName.idx")
    $prevFp  = Get-AuxFingerprint -Files $fpFiles
    $prevIdx = Get-AuxFingerprint -Files @("$JobName.idx")
    $converged = $false

    for ($i = 2; $i -le 6; $i++) {
        Invoke-Step -Title "xelatex 第 $i 轮" -Exe "xelatex" -ExeArgs @("-interaction=nonstopmode", "$JobName.tex") | Out-Null

        $fp = Get-AuxFingerprint -Files $fpFiles
        if ($fp -eq $prevFp) {
            $converged = $true
            Write-Host ("第 {0} 轮后 .toc/.aux/.idx 已稳定，编译收敛。" -f $i) -ForegroundColor Green
            break
        }

        $idxNow = Get-AuxFingerprint -Files @("$JobName.idx")
        if ($idxNow -ne $prevIdx) {
            Invoke-Step -Title "makeindex（页码变动后重排）" -Exe "makeindex" -ExeArgs @("-s", "scrguide.ist", $JobName) -Fatal | Out-Null
            $splitArgs2 = $pythonPre + @("split_index.py")
            if ($splitSupportsJob) { $splitArgs2 += $JobName }
            Invoke-Step -Title "拆分索引（重排后）" -Exe $pythonExe -ExeArgs $splitArgs2 -Fatal | Out-Null
            $prevIdx = $idxNow
        }
        $prevFp = $fp
    }
    if (-not $converged) {
        Write-Warning "6 轮后 .toc/.aux/.idx 仍在变化，页码可能未完全收敛，请检查日志。"
    }

    # ---------- 6. 错误闸门（以最后一轮日志为准，分硬性/可恢复两级） ----------
    $hardPatterns = @(
        '^! Emergency stop',
        '^! ==> Fatal error occurred',
        '^! TeX capacity exceeded',
        '^! LaTeX Error: File .*not found',
        'no output PDF file produced'
    )
    $hardHit = @()
    if (Test-Path -LiteralPath "$JobName.log") {
        foreach ($pat in $hardPatterns) {
            $hardHit += @(Select-String -LiteralPath "$JobName.log" -Pattern $pat)
        }
    }
    $allErrors = Get-LatexFatalErrors -LogPath "$JobName.log"

    if (($hardHit.Count -gt 0) -or ($Strict -and $allErrors.Count -gt 0)) {
        Write-Warning ("编译失败：硬性错误 {0} 处，日志中错误共 {1} 处。" -f $hardHit.Count, $allErrors.Count)
        @($hardHit) + @($allErrors) | Select-Object -First 5 | ForEach-Object {
            Write-Host ("  第 {0} 行：{1}" -f $_.LineNumber, $_.Line.Trim()) -ForegroundColor Yellow
        }
        Write-Host ("请查看 {0}.log；未做清理，日志已保留。" -f $JobName) -ForegroundColor Red
        exit 1
    }

    if ($allErrors.Count -gt 0) {
        # 可恢复错误：nonstopmode 下 TeX 吸收了它们，PDF 仍完整，只提示不阻断
        Write-Warning ("日志中有 {0} 处可恢复错误（行首 '! '），PDF 已照常产出：" -f $allErrors.Count)
        $allErrors | Select-Object -First 3 | ForEach-Object {
            Write-Host ("  第 {0} 行：{1}" -f $_.LineNumber, $_.Line.Trim()) -ForegroundColor Yellow
        }
        Write-Host "  如需把这类错误也当作失败，请加 -Strict。" -ForegroundColor Yellow
    }

    # ---------- 7. 可选清理（只在成功后执行） ----------
    if ($Clean) {
        if (Test-Path -LiteralPath "$JobName.log") {
            Copy-Item -LiteralPath "$JobName.log" -Destination "$JobName.last.log" -Force
        }

        $auxExt = @("aux", "out", "toc", "lof", "lot", "glo", "idx", "ilg", "blg")
        foreach ($e in $auxExt) {
            foreach ($file in @(Get-ChildItem -LiteralPath $WorkDir -File -Filter ("*." + $e))) {
                try { Remove-Item -LiteralPath $file.FullName -Force -ErrorAction Stop }
                catch { Write-Warning ("无法删除 {0}：{1}" -f $file.Name, $_.Exception.Message) }
            }
        }
        # .log 单独删，避免 *.log 把 .last.log 一起匹配掉
        if (Test-Path -LiteralPath "$JobName.log") {
            try { Remove-Item -LiteralPath "$JobName.log" -Force -ErrorAction Stop }
            catch { Write-Warning ("无法删除 {0}.log：{1}" -f $JobName, $_.Exception.Message) }
        }

        Write-Host ("`n已清理纯辅助文件（保留 ind / bbl / pdf / {0}.last.log / 源文件）。" -f $JobName) -ForegroundColor Green
    }

    # ---------- 8. 结果校验 ----------
    if (-not (Test-Path -LiteralPath $pdfPath)) {
        Write-Host ("错误：未生成 {0}.pdf，请查看 {0}.log。" -f $JobName) -ForegroundColor Red
        exit 1
    }

    $pdfItem = Get-Item -LiteralPath $pdfPath
    if ($pdfItem.LastWriteTime -lt $startTime) {
        Write-Host ("错误：{0}.pdf 的修改时间早于本次构建开始，说明本轮没有产出新文件（旧 PDF 不能当作成功）。" -f $JobName) -ForegroundColor Red
        exit 1
    }

    $indCount = @(Get-ChildItem -LiteralPath $WorkDir -File -Filter "*.ind").Count
    $watch.Stop()
    Write-Host ""
    Write-Host ("完成：{0}  ({1:N0} 字节，{2} 个 .ind 文件，用时 {3:N1} 秒)" -f `
        $pdfPath, $pdfItem.Length, $indCount, $watch.Elapsed.TotalSeconds) -ForegroundColor Green
    exit 0
}
finally {
    if ($prevLocation -and (Test-Path -LiteralPath $prevLocation)) {
        Set-Location -LiteralPath $prevLocation -ErrorAction SilentlyContinue
    }
    $env:PATH = $prevPath
}

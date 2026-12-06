<#
.SYNOPSIS
    编译 KOMA-Script 中文手册（scrguide-zh）并重建多部分索引。

.DESCRIPTION
    本脚本在脚本所在目录内按顺序执行完整编译链：

      1. xelatex  第 1 轮  —— 生成 .aux / .idx
      2. bibtex           —— 生成参考文献 .bbl
      3. makeindex        —— 按 scrguide.ist 生成主索引 scrguide-zh.ind
      4. split_index.py   —— 把主索引拆成 7 个分索引
      5. xelatex  第 2 轮
      6. xelatex  第 3 轮  —— 刷新目录、交叉引用、索引页码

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

.PARAMETER Clean
    编译完成后删除纯辅助文件（aux/out/toc/lof/lot/glo/idx/ilg/blg/log），
    保留 .ind、.bbl、.pdf 与全部源文件。默认保留辅助文件，便于排错。

.EXAMPLE
    .\build.ps1
    .\build.ps1 -Clean

.NOTES
    依赖：TeX Live（xelatex / bibtex / makeindex）与 Python 3。
    若运行时提示“在此系统上禁止运行脚本”，先在当前窗口执行：
        Set-ExecutionPolicy -Scope Process Bypass
    或直接用：
        powershell -ExecutionPolicy Bypass -File .\build.ps1
#>

[CmdletBinding()]
param(
    [string]$JobName = "scrguide-zh",
    [switch]$Clean
)

$ErrorActionPreference = "Stop"

# --- 切换到脚本所在目录 ---
$WorkDir = $PSScriptRoot
if (-not $WorkDir) { $WorkDir = Split-Path -Parent $MyInvocation.MyCommand.Path }
Set-Location $WorkDir

# --- 定位 TeX Live：依次探测常见版本安装目录，PATH 已有则直接使用 ---
$texCandidates = @(
    "C:\texlive\2026\bin\windows",
    "C:\texlive\2025\bin\windows",
    "C:\texlive\2024\bin\windows"
)
foreach ($d in $texCandidates) {
    if (Test-Path (Join-Path $d "xelatex.exe")) {
        $env:PATH = "$d;$env:PATH"
        break
    }
}

foreach ($tool in @("xelatex", "bibtex", "makeindex")) {
    if (-not (Get-Command $tool -ErrorAction SilentlyContinue)) {
        Write-Error "未找到 $tool：请安装 TeX Live，并将其 bin\windows 目录加入 PATH。"
        exit 1
    }
}

# --- 定位 Python 3：优先 PATH 中的 python，其次 py 启动器，再退到常见安装目录 ---
$pythonCmd = $null
if (Get-Command python -ErrorAction SilentlyContinue) {
    $pythonCmd = @("python")
}
elseif (Get-Command py -ErrorAction SilentlyContinue) {
    $pythonCmd = @("py", "-3")
}
else {
    $pyGlobs = @(
        "$env:LOCALAPPDATA\Programs\Python\*\python.exe",
        "C:\Python*\python.exe",
        "C:\Program Files\Python*\python.exe",
        "C:\Program Files (x86)\Python*\python.exe"
    )
    foreach ($g in $pyGlobs) {
        $found = Get-ChildItem -Path $g -ErrorAction SilentlyContinue | Select-Object -First 1
        if ($found) { $pythonCmd = @($found.FullName); break }
    }
}
if (-not $pythonCmd) {
    Write-Error "未找到 Python 3：索引拆分步骤需要 python 运行 split_index.py，请先安装 Python 3 并加入 PATH。"
    exit 1
}

function Invoke-Step {
    param(
        [string]$Title,
        [scriptblock]$Action,
        [switch]$Fatal
    )
    Write-Host "`n==== $Title ====" -ForegroundColor Cyan
    & $Action
    $code = $LASTEXITCODE
    if ($code -ne 0) {
        Write-Warning "$Title 退出码 $code（详见对应 .log）。"
        if ($Fatal) { exit $code }
    }
    return $code
}

# 1. xelatex 第 1 轮（生成 aux / idx；非致命断行告警也会返回 1，不中断）
Invoke-Step "xelatex 第 1 轮" { xelatex -interaction=nonstopmode "$JobName.tex" } | Out-Null

# 2. bibtex（文献条目缺失属于致命问题，停止后续步骤）
Invoke-Step "bibtex" { bibtex $JobName } -Fatal | Out-Null

# 3. makeindex 生成主索引
Invoke-Step "makeindex" { makeindex -s scrguide.ist $JobName } -Fatal | Out-Null

# 4. 拆分主索引为 7 个分索引
Invoke-Step "拆分索引 split_index.py" { & $pythonCmd split_index.py } -Fatal | Out-Null

# 5. xelatex 第 2 轮
Invoke-Step "xelatex 第 2 轮" { xelatex -interaction=nonstopmode "$JobName.tex" } | Out-Null

# 6. xelatex 第 3 轮
Invoke-Step "xelatex 第 3 轮" { xelatex -interaction=nonstopmode "$JobName.tex" } | Out-Null

# 可选：清理纯辅助文件（保留 ind / bbl / pdf / 源文件）
if ($Clean) {
    $auxExt = @("aux", "out", "toc", "lof", "lot", "glo", "idx", "ilg", "blg", "log")
    foreach ($e in $auxExt) {
        Get-ChildItem -File -Filter ("*." + $e) | Remove-Item -Force
    }
    Write-Host "`n已清理纯辅助文件（保留 ind / bbl / pdf / 源文件）。" -ForegroundColor Green
}

$pdf = Join-Path $WorkDir "$JobName.pdf"
if (Test-Path $pdf) {
    $sz = (Get-Item $pdf).Length
    Write-Host ("`n完成：{0}  ({1:N0}  字节)" -f $pdf, $sz) -ForegroundColor Green
    exit 0
}
else {
    Write-Warning "未生成 PDF，请查看编译日志。"
    exit 1
}

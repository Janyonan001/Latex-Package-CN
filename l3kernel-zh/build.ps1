# build.ps1 — 编译 LaTeX3 中文版文档 source3-zh.pdf
#   三遍 xelatex + makeindex（索引、变更表）
#
# 用法（在本目录下）：
#   powershell -ExecutionPolicy Bypass -File .\build.ps1
#   .\build.ps1 -Clean      先清掉中间文件再编译（上次编译被中断后必须这样）
#   .\build.ps1 -NoPause    结束时不停顿（给批处理/自动化调用）
#
# 说明：脚本会自动查找 TeX Live 的 bin 目录；编译结束会等你按回车再关窗口。
param(
    [switch]$Clean,
    [switch]$NoPause,
    [string]$WorkDir
)

$ErrorActionPreference = 'Continue'

try {

# ---------- 1. 工作目录 ----------
if (-not $WorkDir) {
    if ($PSScriptRoot) { $WorkDir = $PSScriptRoot } else { $WorkDir = (Get-Location).Path }
}
if (-not (Test-Path -LiteralPath $WorkDir)) { throw "工作目录不存在：$WorkDir" }
Set-Location -LiteralPath $WorkDir
Write-Host "工作目录: $WorkDir"

if (-not (Test-Path -LiteralPath 'source3-zh.tex')) {
    throw '当前目录里没有 source3-zh.tex，请把脚本放在 l3kernel-zh 目录下运行。'
}

# ---------- 2. 找 TeX Live（PATH 里没有就自动补上） ----------
if (-not (Get-Command xelatex -ErrorAction SilentlyContinue)) {
    $cands = @()
    if (Test-Path -LiteralPath 'C:\texlive') {
        Get-ChildItem -LiteralPath 'C:\texlive' -Directory |
            Sort-Object Name -Descending |
            ForEach-Object { $cands += (Join-Path $_.FullName 'bin\windows') }
    }
    $cands += 'C:\Program Files\MiKTeX\miktex\bin\x64'
    foreach ($c in $cands) {
        if ((Test-Path -LiteralPath (Join-Path $c 'xelatex.exe'))) {
            $env:PATH = "$c;$env:PATH"
            Write-Host "已自动加入 PATH: $c"
            break
        }
    }
}
if (-not (Get-Command xelatex -ErrorAction SilentlyContinue)) {
    throw '找不到 xelatex：请确认已安装 TeX Live，或把 C:\texlive\2026\bin\windows 加进系统 PATH。'
}
if (-not (Get-Command makeindex -ErrorAction SilentlyContinue)) {
    throw '找不到 makeindex：它应该和 xelatex 在同一个 bin 目录里。'
}
Write-Host ('xelatex  : ' + (Get-Command xelatex).Source)
Write-Host ('makeindex: ' + (Get-Command makeindex).Source)

# ---------- 3. 处理上次中断留下的残缺文件 ----------
# 症状：日志里出现 "File ended while scanning use of \@writefile"
# 原因：.toc / .out / .aux 写了一半就被强行关掉，下一轮读到半截就报错
$needClean = $Clean.IsPresent
if (-not $needClean) {
    foreach ($ext in @('toc', 'out', 'aux')) {
        $p = "source3-zh.$ext"
        if (Test-Path -LiteralPath $p) {
            $fi = Get-Item -LiteralPath $p
            if ($fi.Length -eq 0) { $needClean = $true; break }
            $bytes = [System.IO.File]::ReadAllBytes($p)
            $last = $bytes[$bytes.Length - 1]
            if ($last -ne 10 -and $last -ne 13) { $needClean = $true; break }
        }
    }
}
if ($needClean) {
    Write-Host '检测到残缺的中间文件（上次编译没跑完），先清理……'
    foreach ($ext in @('aux', 'toc', 'out', 'idx', 'ind', 'gls', 'glo', 'hd', 'ilg')) {
        $p = "source3-zh.$ext"
        if (Test-Path -LiteralPath $p) { Remove-Item -LiteralPath $p -Force -ErrorAction SilentlyContinue }
    }
}
if ((Test-Path -LiteralPath 'source3-zh.pdf') -and ((Get-Item -LiteralPath 'source3-zh.pdf').Length -eq 0)) {
    Remove-Item -LiteralPath 'source3-zh.pdf' -Force -ErrorAction SilentlyContinue
}

# ---------- 4. 编译 ----------
$start = Get-Date

function Invoke-XeLaTeX([string]$n) {
    Write-Host "=== pass ${n}: xelatex ==="
    $outFile = "build-pass$n.txt"
    & xelatex -interaction=nonstopmode -file-line-error source3-zh.tex *> $outFile
    if ($LASTEXITCODE -ne 0) {
        Write-Host "  WARN: pass $n 退出码 $LASTEXITCODE，末尾输出：" -ForegroundColor Yellow
        Get-Content -LiteralPath $outFile -Tail 15 | ForEach-Object { Write-Host "    $_" }
    }
}

Write-Host '开始编译（完整三遍大约 15～20 分钟，请不要关窗口）……'
Invoke-XeLaTeX 1

Write-Host ''
Write-Host '=== makeindex（索引） ==='
& makeindex -s gind.ist -o source3-zh.ind source3-zh.idx *> build-index.txt
if ($LASTEXITCODE -ne 0) { Write-Host '  WARN: makeindex 索引这一步出错，详情见 build-index.txt' -ForegroundColor Yellow }

Write-Host '=== makeindex（变更表） ==='
& makeindex -s gglo.ist -o source3-zh.gls source3-zh.glo *> build-glossary.txt
if ($LASTEXITCODE -ne 0) { Write-Host '  WARN: makeindex 变更表这一步出错，详情见 build-glossary.txt' -ForegroundColor Yellow }

Invoke-XeLaTeX 2
Invoke-XeLaTeX 3

# ---------- 5. 结果摘要 ----------
$elapsed = [int]((Get-Date) - $start).TotalSeconds
Write-Host ''
Write-Host ('编译耗时: {0} 秒' -f $elapsed)

if (-not (Test-Path -LiteralPath 'source3-zh.pdf')) {
    throw '没有生成 source3-zh.pdf。请看 source3-zh.log 里的第一个 "!" 错误。'
}
$pdfItem = Get-Item -LiteralPath 'source3-zh.pdf'
Write-Host ('source3-zh.pdf 已生成: {0:N0} 字节' -f $pdfItem.Length)

$logPath = 'source3-zh.log'
if (Test-Path -LiteralPath $logPath) {
    $logText = Get-Content -LiteralPath $logPath -Raw -Encoding UTF8

    $errCount     = ([regex]::Matches($logText, '(?m)^!')).Count
    $braceCount   = ([regex]::Matches($logText, 'Missing \{')).Count
    $hboxCount    = ([regex]::Matches($logText, 'Overfull \\hbox')).Count
    $vboxCount    = ([regex]::Matches($logText, 'Overfull \\vbox')).Count
    $undefRefs    = ([regex]::Matches($logText, 'undefined on input')).Count
    $pages        = ([regex]::Matches($logText, 'Output written on source3-zh\.pdf \((\d+) page')).Count

    Write-Host ''
    Write-Host '--- 日志摘要 ---'
    Write-Host ("硬错误(!)            : {0}" -f $errCount)
    Write-Host ("Missing 花括号       : {0}" -f $braceCount)
    Write-Host ("Overfull \hbox      : {0}" -f $hboxCount)
    Write-Host ("Overfull \vbox      : {0}" -f $vboxCount)
    Write-Host ("未定义交叉引用        : {0}" -f $undefRefs)
    $m = [regex]::Match($logText, 'Output written on source3-zh\.pdf \((\d+) pages')
    if ($m.Success) { Write-Host ("页数                : {0}" -f $m.Groups[1].Value) }

    if ($errCount -gt 0) {
        Write-Host ''
        Write-Host '有硬错误，前几处定位：' -ForegroundColor Red
        Select-String -LiteralPath $logPath -Pattern '^\S+:\d+: ' |
            Select-Object -First 5 |
            ForEach-Object { Write-Host ('  ' + $_.Line) -ForegroundColor Red }
        Write-Host '（完整信息见 source3-zh.log）'
    }
}

Write-Host ''
Write-Host '完成。'
}
catch {
    Write-Host ''
    Write-Host ('出错了：' + $_.Exception.Message) -ForegroundColor Red
    Write-Host '常见原因：1) 没有装 TeX Live；2) 上次编译被中断，请用 .\build.ps1 -Clean 重跑；3) 目录里缺 .dtx 文件。'
}
finally {
    if (-not $NoPause) {
        Write-Host ''
        Read-Host '按回车键关闭窗口'
    }
}

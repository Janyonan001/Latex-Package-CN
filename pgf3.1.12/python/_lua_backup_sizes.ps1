$ErrorActionPreference = 'Continue'
$src = 'C:\texlive\2026\texmf-dist\tex\generic\pgf\graphdrawing\lua\'
$bak = 'F:\pgf\_lua_orig_backup\'
if (-not (Test-Path $bak)) {
    New-Item -ItemType Directory -Path $bak -Force | Out-Null
    Copy-Item -Path $src -Destination $bak -Recurse -Force
    'backup created: ' + (Test-Path $bak)
} else {
    'backup already exists'
}
$targets = Get-Content 'F:\pgf\_lua_targets.txt' -Encoding UTF8
$targets += 'C:\texlive\2026\texmf-dist\tex\generic\pgf\graphdrawing\lua\pgf.lua'
$rows = foreach ($t in $targets) {
    $f = Get-Item $t
    [PSCustomObject]@{ Path = $t; Size = $f.Length; Rel = $t.Substring('C:\texlive\2026\texmf-dist\tex\generic\pgf\graphdrawing\lua\pgf\'.Length) }
}
$rows = $rows | Sort-Object Size -Descending
'total files: ' + $rows.Count
'total bytes: ' + (($rows | Measure-Object Size -Sum).Sum)
'--- sizes ---'
$rows | Format-Table -AutoSize | Out-String -Width 300

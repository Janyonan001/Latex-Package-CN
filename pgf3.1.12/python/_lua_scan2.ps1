$ErrorActionPreference = 'Continue'
$base = 'C:\texlive\2026\texmf-dist\tex\generic\pgf\graphdrawing\lua\pgf\'
$out = New-Object System.Collections.Generic.List[string]
Get-ChildItem 'F:\pgf\pgfmanual-en-*.tex' -File | ForEach-Object {
    $c = Get-Content $_.FullName -Encoding UTF8
    foreach ($l in $c) {
        $t = $l.TrimStart()
        if ($t.StartsWith('%')) { continue }
        if ($t -match '^\\includeluadocumentationof\{([^}]+)\}') {
            $out.Add($Matches[1])
        }
    }
}
$uniq = $out | Sort-Object -Unique
"live_unique=" + $uniq.Count
$missing = @()
$resolved = @()
foreach ($m in $uniq) {
    if ($m -eq 'pgf') { $rel = 'pgf.lua' }
    else { $rel = (($m -replace '^pgf\.', '') -replace '\.', '\') + '.lua' }
    $p = $base + $rel
    if (Test-Path $p) { $resolved += $p } else { $missing += ($m + ' -> ' + $p) }
}
"resolved=" + $resolved.Count + " missing=" + $missing.Count
if ($missing.Count -gt 0) { '--- missing ---'; $missing }
$resolved | Set-Content 'F:\pgf\_lua_targets.txt' -Encoding UTF8
'--- target files ---'
$resolved

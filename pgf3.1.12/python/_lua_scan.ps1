$ErrorActionPreference = 'Continue'
$out = New-Object System.Collections.Generic.List[string]
Get-ChildItem 'F:\pgf\pgfmanual-en-*.tex' -File | ForEach-Object {
    $c = Get-Content $_.FullName -Encoding UTF8
    foreach ($l in $c) {
        if ($l -match '\\includeluadocumentationof\{([^}]+)\}') {
            $out.Add($Matches[1])
        }
    }
}
$uniq = $out | Sort-Object -Unique
"unique=" + $uniq.Count
$uniq | Set-Content 'F:\pgf\_lua_modules.txt' -Encoding UTF8
'--- module list ---'
$uniq
'--- root files ---'
'lua\pgf.lua exists: ' + (Test-Path 'C:\texlive\2026\texmf-dist\tex\generic\pgf\graphdrawing\lua\pgf.lua')
'lua\pgf\gd.lua exists: ' + (Test-Path 'C:\texlive\2026\texmf-dist\tex\generic\pgf\graphdrawing\lua\pgf\gd.lua')

$files = @('l3keys.dtx','l3coffins.dtx','l3color.dtx')
foreach ($f in $files) {
    Write-Host "`n=== $f ==="
    $p = "F:\l3kernel\zh\$f"
    $lines = Get-Content $p -Encoding UTF8
    $inDoc = $false
    for ($i = 0; $i -lt $lines.Count; $i++) {
        $ln = $lines[$i]
        if ($ln -match '^%\s*\\begin\{documentation\}') { $inDoc = $true; continue }
        if ($ln -match '^%\s*\\end\{documentation\}') { $inDoc = $false }
        if (-not $inDoc) { continue }
        if ($ln.Trim() -eq '%') { continue }
        if ($ln -match '[\u4e00-\u9fff]') { continue }
        # Skip lines that are purely LaTeX commands or code
        if ($ln -match '^\s*%\s*\\(begin|end|cs|meta|tn|pkg|Arg|DescribeMacro|changes|enquote|label|index|url|href|texttt|emph|textit|textbf|textsf|footnote|MakeUppercase|MakeLowercase|centering|newcommand|renewcommand|providecommand|Declare|keys_define|coffin_|color_|sys_|file_|regex_|fp_|msg_|prg_|tl_|str_|int_|seq_|clist_|prop_|skip_|box_|quark_|token_|flag_|cctab|bitset|intarray|fparray|graphics|opacity|pdf_|text_|unicode|benchmark|legacy|luatex|sort|expan|basics|bootstrap|names|kernel|vspace|hspace|par|noindent|medskip|bigskip|smallskip)') { continue }
        # Skip lines that look like syntax/code (start with cs, Arg, etc)
        if ($ln -match '^\s*%\s*\\(cs|Arg|meta|tn|texttt)') { continue }
        # Skip lines that are just |...| verbatim or code
        if ($ln -match '^\s*%\s*\|') { continue }
        # Skip empty % lines
        Write-Host "  L$($i+1): $ln"
    }
}

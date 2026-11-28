import re

files = {
  'l3fp-aux.dtx': ('l3fp-aux.dtx', '2011-2026'),
  'l3fp-basics.dtx': ('l3fp-basics.dtx', '2011-2026'),
  'l3fp-parse.dtx': ('l3fp-parse.dtx', '2011-2026'),
  'l3int.dtx': ('l3int.dtx', '1990-2026'),
  'l3seq.dtx': ('l3seq.dtx', '1990-2026'),
}

tmpl = """\\iffalse meta-comment

文件：{fn}

版权（C）{yr} LaTeX 项目组

本文件可以按照 LaTeX 项目公共许可证（LPPL）的条件进行分发和/或修改，
无论是该许可证的 1.3c 版本，还是（由您选择）任何更新的版本。
该许可证的最新版本位于文件
之中，具体地址如下：

https://www.latex-project.org/lppl.txt

本文件是"l3kernel 宏包集"（LPPL 所称的"作品"）的一部分，
该宏包集中的所有文件必须一起分发。

-----------------------------------------------------------------------

该宏包集的开发版本可以在

https://github.com/latex3/latex3

找到，供感兴趣的人士使用。"""

for f,(fn,yr) in files.items():
    p = f + '/C001.txt'
    with open(p,'r',encoding='utf-8') as fh:
        txt = fh.read()
    newblock = '###SEG 0000###\n' + tmpl.format(fn=fn, yr=yr) + '\n\n'
    txt2 = re.sub(r'###SEG 0000###.*?(?=###SEG 0001###)', lambda m: newblock, txt, flags=re.S)
    with open(p,'w',encoding='utf-8',newline='\n') as fh:
        fh.write(txt2)
    print(f, 'done')

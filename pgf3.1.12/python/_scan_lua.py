import os, re

# 扫描 graphdrawing lua 目录下所有 .lua 文件，统计中英文含量
base = r'C:\texlive\2026\texmf-dist\tex\generic\pgf\graphdrawing\lua\pgf\gd'
HAN = re.compile(r'[\u4e00-\u9fff]')
LAT = re.compile(r'[A-Za-z]')

print(f"{'文件':<75} {'汉字':>6} {'字母':>7}")
for root, dirs, files in os.walk(base):
    for f in sorted(files):
        if not f.endswith('.lua'):
            continue
        path = os.path.join(root, f)
        with open(path, encoding='utf-8', errors='replace') as fh:
            txt = fh.read()
        han = len(HAN.findall(txt))
        lat = len(LAT.findall(txt))
        rel = path.replace(base + '\\', '').replace(base + '/', '')
        # 只关注有较多文本的文件（字母>800 视为可能含文档文本）
        if lat > 800:
            print(f"{rel:<75} {han:>6} {lat:>7}")

print("\n=== 其他相关 lua（manual 目录）===")
base2 = r'C:\texlive\2026\texmf-dist\tex\generic\pgf\lua\pgf\manual'
if os.path.isdir(base2):
    for f in sorted(os.listdir(base2)):
        path = os.path.join(base2, f)
        with open(path, encoding='utf-8', errors='replace') as fh:
            txt = fh.read()
        han = len(HAN.findall(txt))
        lat = len(LAT.findall(txt))
        if lat > 500:
            print(f"{f:<75} {han:>6} {lat:>7}")

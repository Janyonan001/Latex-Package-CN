import re

with open(r'F:\pgf\pgfmanual.pdf', 'rb') as f:
    data = f.read()

print("文件大小:", len(data))
# 检查 Outlines 对象
outlines = re.findall(rb'/Outlines\s+(\d+)\s+\d+\s+R', data)
print("/Outlines 引用:", outlines[:5])

# 查找 /Outlines 对象定义处的 /Count
m = re.search(rb'/Outlines\s+\d+\s+\d+\s+R', data)
if m:
    print("存在 /Outlines 引用:", m.group(0))
    # 尝试找其 Count
for m in re.finditer(rb'/Type\s*/Outlines', data):
    seg = data[m.start()-200:m.start()+200]
    c = re.search(rb'/Count\s+(-?\d+)', seg)
    print("Outlines 对象段 Count:", c.group(1) if c else "未找到")

# 查找任何 bookmark 类型的对象
bm = re.findall(rb'/Type\s*/Bookmark', data)
print("Bookmark 对象数:", len(bm))

# 查找 Title 数量（书签条目）
titles = re.findall(rb'/Title\s*\(', data)
print("括号式 Title 数:", len(titles))
titles2 = re.findall(rb'/Title\s*<', data)
print("十六进制 Title 数:", len(titles2))

# /Count 在根目录 catalog 的 Pages /Outlines 引用
catalog = re.search(rb'<<([^>]*)/Type\s*/Catalog[^>]*>>', data, re.S)
print("\nCatalog 摘要匹配:", bool(catalog))

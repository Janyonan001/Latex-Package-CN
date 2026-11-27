import re, zlib

def parse_pdf(path):
    data = open(path, 'rb').read()
    # 找所有对象流（/Type /ObjStm）
    objstms = []
    for m in re.finditer(rb'(\d+)\s+(\d+)\s+obj\b.*?stream\r?\n(.*?)endstream', data, re.S):
        num = int(m.group(1))
        stream = m.group(3)
        if b'/Type/ObjStm' in stream[:200] or b'/Type /ObjStm' in stream[:200] or b'/ObjStm' in stream[:200]:
            objstms.append((num, stream))
    return data, objstms

def decompress(stream):
    # 跳过 stream 前可能的长度头，直接 zlib
    return zlib.decompress(stream)

data, objstms = parse_pdf(r'F:\pgf\_bmtest.pdf')
print("对象流数量:", len(objstms))
all_text = data
for num, st in objstms:
    try:
        d = decompress(st)
        all_text += d
    except Exception as e:
        print(f"对象流 {num} 解压失败: {e}")

print("\n=== 书签相关对象搜索（含解压后）===")
for pat in [rb'/Outlines\s+\d+\s+\d+\s+R', rb'/Type\s*/Outlines', rb'/Title', rb'/Dest\s*\[', rb'/First\s+\d+', rb'/Last\s+\d+', rb'/Parent\s+\d+']:
    ms = re.findall(pat, all_text)
    print(f"{pat.decode()}: {len(ms)} 处, 示例: {ms[:3]}")

# 找 Catalog 对象原文
cat = re.search(rb'<<([^>]{0,2000})/Type\s*/Catalog', data, re.S)
if cat:
    print("\nCatalog 原文(前600):", cat.group(1)[:600])
else:
    print("\nCatalog 未找到明文，搜索近似...")
    idx = data.find(b'/Catalog')
    print("Catalog 关键字位置附近:", data[max(0,idx-200):idx+200] if idx>=0 else "无")

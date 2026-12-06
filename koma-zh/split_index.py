# 复刻 KOMA-Script 官方外部索引拆分处理器：
# 读主索引 scrguide-zh.ind，按条目内 UseIndex{<target>} 把条目拆分到
# scrguide-zh-<target>.ind（gen/cmd/len/elm/fil/opt/hok）。
# 无 UseIndex 标记的条目归入 gen。
# 按字节处理，保留原始字节（文件含混合编码字节），不做解码/重编码。

import re
import os

BASE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(BASE, "scrguide-zh.ind")
TARGETS = ["gen", "cmd", "len", "elm", "fil", "opt", "hok"]

ITEM_RE = re.compile(rb"^\s*\\(?:item|subitem|subsubitem)\b")
USEIDX_RE = re.compile(rb"\\UseIndex\s*\{(\w+)\}")
SECTION_RE = re.compile(rb"\\indexsection\{")
SEC_FULL_RE = re.compile(rb"\\indexsection\{([^}]*)\}")


def sanitize_sections(data):
    """清洗 makeindex 为中文排序键生成的损坏分组标题。

    经典 makeindex 按单字节处理 UTF-8，中文首字的三字节被截断为首字节，
    形成非法 UTF-8（如 \\indexsection{\\xe4}），编译时渲染为替换符乱码方块。
    此类无法按 UTF-8 解码的分组标题一律置空；合法的空标题与 A–Z 标题保留。
    """
    def repl(m):
        body = m.group(1)
        try:
            body.decode("utf-8")
            return m.group(0)
        except UnicodeDecodeError:
            return rb"\indexsection{}"
    return SEC_FULL_RE.sub(repl, data)


def main():
    with open(SRC, "rb") as f:
        data = f.read()
    data = sanitize_sections(data)
    # 回写清洗后的主索引，避免损坏字节残留
    with open(SRC, "wb") as f:
        f.write(data)
    lines = data.splitlines(keepends=False)

    groups = []
    pending_sections = []
    current = None

    def flush():
        nonlocal current
        if current is not None:
            groups.append((list(pending_sections), current))
            pending_sections.clear()
            current = None

    for ln in lines:
        if ln.strip() in (rb"\begin{theindex}", rb"\end{theindex}"):
            continue
        if SECTION_RE.search(ln):
            flush()
            pending_sections.append(ln)
            continue
        if ITEM_RE.match(ln):
            flush()
            current = [ln]
            continue
        if current is not None:
            current.append(ln)
    flush()

    buckets = {t: [] for t in TARGETS}
    last_target = b"gen"
    for sections, glines in groups:
        text = b"\n".join(glines)
        m = USEIDX_RE.search(text)
        if m:
            target = m.group(1).decode("ascii")
            last_target = target.encode("ascii")
        else:
            target = last_target.decode("ascii")
        if target not in buckets:
            target = "gen"
        block = sections + glines
        buckets[target].append(b"\n".join(block))

    header = b"\\begin{theindex}\n\n"
    footer = b"\n\\end{theindex}\n"
    for t in TARGETS:
        out = os.path.join(BASE, "scrguide-zh-%s.ind" % t)
        body = b"\n\n".join(buckets[t])
        with open(out, "wb") as f:
            f.write(header)
            if body:
                f.write(body + b"\n")
            f.write(footer)
        print("%-5s entries=%d -> %s" % (t, len(buckets[t]), os.path.basename(out)))


if __name__ == "__main__":
    main()

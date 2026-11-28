import json, re, sys, os

work = r"C:\Users\jin\DoubaoWork\chats\2026-10-25\new-chat\l3kernel-zh\work\l3skip.dtx"
with open(os.path.join(work, "segments.json"), encoding="utf-8") as f:
    segs = json.load(f)

expected = {}
for s in segs["segments"]:
    if s.get("kind") == "doc":
        expected[s["n"]] = s["nlines"]

def load():
    with open(os.path.join(work, "C001.txt"), encoding="utf-8") as f:
        return f.read().split("\n")

def save(lines):
    with open(os.path.join(work, "C001.txt"), "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(lines))

def parse(lines):
    blocks = {}
    cur = None
    for line in lines:
        m = re.match(r"^###SEG (\d+)###$", line)
        if m:
            cur = int(m.group(1))
            blocks[cur] = []
        elif cur is not None:
            blocks[cur].append(line)
    return blocks

def is_prose(l):
    s = l.strip()
    if not s: return False
    if s.startswith("\\"): return False
    if s.startswith("|"): return False
    if s.startswith("~"): return False
    return True

for iteration in range(30):
    lines = load()
    blocks = parse(lines)
    out = []
    changed = False
    for idx in sorted(blocks.keys()):
        out.append(f"###SEG {idx:04d}###")
        cur = list(blocks[idx])
        exp = expected.get(idx, len(cur))
        while cur and cur[-1] == "" and len(cur) > exp:
            cur.pop()
            changed = True
        diff = len(cur) - exp
        if diff == 0:
            out.extend(cur)
            continue
        if diff > 0:
            i = 0
            merges = 0
            while i < len(cur)-1 and merges < diff:
                if is_prose(cur[i]) and is_prose(cur[i+1]):
                    cur[i] = cur[i] + cur[i+1]
                    del cur[i+1]
                    merges += 1
                    changed = True
                else:
                    i += 1
            out.extend(cur)
        else:
            need = -diff
            splits = 0
            while splits < need:
                best = -1
                bestlen = 0
                for i, l in enumerate(cur):
                    if is_prose(l) and len(l) > bestlen:
                        best = i
                        bestlen = len(l)
                if best < 0 or bestlen < 10:
                    break
                text = cur[best]
                mid = len(text)//2
                bestpos = -1
                for off in range(0, len(text)):
                    for p in (mid-off, mid+off):
                        if 0 <= p < len(text) and text[p] in "，。；、":
                            bestpos = p+1
                            break
                    if bestpos > 0:
                        break
                if bestpos < 0:
                    for off in range(0, len(text)):
                        for p in (mid-off, mid+off):
                            if 0 <= p < len(text) and text[p] == " ":
                                bestpos = p+1
                                break
                        if bestpos > 0:
                            break
                if bestpos < 0:
                    break
                cur[best:best+1] = [text[:bestpos], text[bestpos:]]
                splits += 1
                changed = True
            out.extend(cur)
    save(out)
    if not changed:
        break

lines = load()
blocks = parse(lines)
bad = 0
for idx in sorted(blocks.keys()):
    exp = expected.get(idx)
    got = len(blocks[idx])
    if exp != got:
        print(f"seg {idx}: {got} vs {exp}")
        bad += 1
print(f"remaining bad: {bad}")

import json, re, sys, os

work = r"C:\Users\jin\DoubaoWork\chats\2026-10-25\new-chat\l3kernel-zh\work\l3token.dtx"
with open(os.path.join(work, "segments.json"), encoding="utf-8") as f:
    segs = json.load(f)

# expected line counts
expected = {}
for s in segs["segments"]:
    if s.get("kind") == "doc":
        expected[s["n"]] = s["nlines"]

# parse C001.txt
with open(os.path.join(work, "C001.txt"), encoding="utf-8") as f:
    lines = f.read().split("\n")

# group by ###SEG NNNN###
blocks = {}
cur = None
for line in lines:
    m = re.match(r"^###SEG (\d+)###$", line)
    if m:
        cur = int(m.group(1))
        blocks[cur] = []
    elif cur is not None:
        blocks[cur].append(line)

# For each block, adjust line count to match expected
# Strategy: for blocks that are too short, split long prose lines.
# For blocks that are too long, merge short lines.

def split_line(text, target_pieces):
    """Split a line into target_pieces roughly equal parts by Chinese chars."""
    if target_pieces <= 1:
        return [text]
    # split at punctuation boundaries
    # find all split points (after Chinese punctuation)
    parts = []
    cur = ""
    i = 0
    # simple: split on 。；，、 and TeX punctuation boundaries
    tokens = re.split(r"([，。；、！？])", text)
    # recombine
    pieces = []
    buf = ""
    for t in tokens:
        buf += t
        if t in "，。；、！？" and buf.strip():
            pieces.append(buf)
            buf = ""
    if buf.strip():
        pieces.append(buf)
    if len(pieces) <= target_pieces:
        # need more splits - split long pieces
        result = pieces
    else:
        # merge pieces into target_pieces groups
        result = []
        groups = [[] for _ in range(target_pieces)]
        # distribute pieces round-robin-ish
        per = max(1, len(pieces) // target_pieces)
        idx = 0
        for i, p in enumerate(pieces):
            groups[min(idx, target_pieces-1)].append(p)
            if (i+1) % per == 0 and idx < target_pieces-1:
                idx += 1
        result = ["".join(g) for g in groups]
    return result

out = []
for idx in sorted(blocks.keys()):
    out.append(f"###SEG {idx:04d}###")
    cur_lines = blocks[idx]
    exp = expected.get(idx, len(cur_lines))
    # strip trailing empty lines added by block boundary
    while cur_lines and cur_lines[-1] == "" and len(cur_lines) > exp:
        cur_lines.pop()
    # now adjust
    if len(cur_lines) == exp:
        out.extend(cur_lines)
    elif len(cur_lines) < exp:
        # need to split lines
        need = exp - len(cur_lines)
        # find the longest lines (non-empty, non-markup) to split
        # score lines by length
        scored = []
        for i, l in enumerate(cur_lines):
            if l.strip() and not l.strip().startswith("\\") and not l.strip().startswith("|"):
                scored.append((len(l), i))
        scored.sort(reverse=True)
        # split the longest lines
        lines_copy = list(cur_lines)
        splits_done = 0
        for length, i in scored:
            if splits_done >= need:
                break
            if len(lines_copy[i]) < 20:
                continue
            # split at a good boundary around middle
            text = lines_copy[i]
            mid = len(text) // 2
            # find nearest punctuation
            best = mid
            for offset in range(0, len(text)):
                for pos in (mid - offset, mid + offset):
                    if 0 <= pos < len(text) and text[pos] in "，。；、":
                        best = pos + 1
                        break
                else:
                    continue
                break
            part1 = text[:best]
            part2 = text[best:]
            lines_copy[i:i+1] = [part1, part2]
            splits_done += 1
        out.extend(lines_copy)
    else:
        # too many lines - merge consecutive short prose lines
        extra = len(cur_lines) - exp
        lines_copy = list(cur_lines)
        merged = 0
        i = 0
        while i < len(lines_copy)-1 and merged < extra:
            # merge line i and i+1 if both are prose
            a = lines_copy[i].strip()
            b = lines_copy[i+1].strip()
            if (a and not a.startswith("\\") and not a.startswith("|")
                and b and not b.startswith("\\") and not b.startswith("|")):
                lines_copy[i] = lines_copy[i] + lines_copy[i+1]
                del lines_copy[i+1]
                merged += 1
            else:
                i += 1
        out.extend(lines_copy)

with open(os.path.join(work, "C001.txt"), "w", encoding="utf-8", newline="\n") as f:
    f.write("\n".join(out))

# verify
for idx in sorted(blocks.keys()):
    exp = expected.get(idx)
    # count in output
    pass
print("done")

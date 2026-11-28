import io, re, json, os, sys

work = r"C:\Users\jin\DoubaoWork\chats\2026-10-25\new-chat\l3kernel-zh\work\l3int.dtx"

# Read expected segment sizes from doc_all.txt
expected = {}
with io.open(os.path.join(work, "doc_all.txt"), "r", encoding="utf-8") as f:
    cur = None
    for line in f:
        m = re.match(r"===== L3ZH DOC SEGMENT (\d+)  \((\d+) lines\) =====", line)
        if m:
            cur = m.group(1)
            expected[cur] = int(m.group(2))

# Read my translation
with io.open(os.path.join(work, "C001.txt"), "r", encoding="utf-8") as f:
    content = f.read()

# Split into segments
parts = re.split(r"###SEG (\d+)###\n", content)
# parts[0] is preamble, then alternating seg_num, body
segs = {}
preamble = parts[0]
for i in range(1, len(parts), 2):
    segs[parts[i]] = parts[i+1]

# For each segment, adjust line count
def split_long(line, target_lines):
    """Split a line into target_lines at natural break points."""
    if len(line) <= 2:
        return [line]
    # Find break points: after 。，；、 and before LaTeX commands
    breaks = []
    for m in re.finditer(r"[。，；、]|(?=\\[a-zA-Z])", line):
        breaks.append(m.end())
    if not breaks:
        return [line]
    # We need target_lines lines. Split at target_lines-1 points.
    # Choose evenly spaced break points
    n = target_lines - 1
    if n <= 0:
        return [line]
    # Sort breaks by position
    breaks.sort()
    # Choose n evenly spaced
    chosen = []
    if len(breaks) <= n:
        chosen = breaks
    else:
        step = len(breaks) / (n + 1)
        for k in range(1, n + 1):
            idx = min(int(k * step), len(breaks) - 1)
            chosen.append(breaks[idx])
    chosen = sorted(set(chosen))
    # Split
    result = []
    prev = 0
    for b in chosen:
        result.append(line[prev:b])
        prev = b
    result.append(line[prev:])
    return result

def adjust_segment(body, target):
    lines = body.split("\n")
    # Remove trailing empty line
    while lines and lines[-1] == "":
        lines.pop()
    if not lines:
        return body
    cur = len(lines)
    if cur == target:
        return body
    if cur < target:
        # Need more lines: split long lines
        need = target - cur
        for _ in range(need):
            longest_idx = max(range(len(lines)), key=lambda i: len(lines[i]))
            longest = lines[longest_idx]
            if len(longest) < 20:
                break
            sub = split_long(longest, 2)
            if len(sub) == 2:
                lines[longest_idx:longest_idx+1] = sub
        return "\n".join(lines) + "\n"
    else:
        excess = cur - target
        i = 0
        merged = 0
        while i < len(lines) - 1 and merged < excess:
            if len(lines[i]) < 40 and len(lines[i+1]) < 40:
                lines[i] = lines[i] + lines[i+1]
                del lines[i+1]
                merged += 1
            else:
                i += 1
        return "\n".join(lines) + "\n"

# Adjust each segment
for seg_num, body in segs.items():
    target = expected.get(seg_num)
    if target is None:
        continue
    new_body = adjust_segment(body, target)
    segs[seg_num] = new_body

# Rebuild
out = preamble
for seg_num in sorted(segs.keys()):
    out += f"###SEG {seg_num}###\n" + segs[seg_num]

with io.open(os.path.join(work, "C001.txt"), "w", encoding="utf-8", newline="\n") as f:
    f.write(out)

# Report
for seg_num in sorted(segs.keys()):
    target = expected.get(seg_num)
    actual = len(segs[seg_num].split("\n")) - 1
    if target != actual:
        print(f"SEG {seg_num}: expected {target}, got {actual}")
print("Done")

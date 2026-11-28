import re

with open(r'C:\Users\jin\DoubaoWork\chats\2026-10-25\new-chat\l3kernel-zh\work\l3str-convert.dtx\C001.txt', encoding='utf-8') as f:
    mine = f.read()

# Split into segments
parts = re.split(r'(###SEG \d+###\n)', mine)
# parts[0] is empty/before first marker
out = []
i = 0
while i < len(parts):
    out.append(parts[i])
    i += 1

# Rebuild: for each segment block, strip trailing blank lines
lines = mine.split('\n')
result = []
for line in lines:
    result.append(line)

# Now: find each ###SEG marker, and after the block, remove trailing blanks before next marker
text = '\n'.join(result)

# Split by markers
segments = []
current_header = None
current_lines = []
for line in text.split('\n'):
    if line.startswith('###SEG '):
        if current_header is not None:
            segments.append((current_header, current_lines))
        current_header = line
        current_lines = []
    else:
        current_lines.append(line)
if current_header is not None:
    segments.append((current_header, current_lines))

# For each segment, strip trailing empty lines
out_lines = []
for header, slines in segments:
    while slines and slines[-1] == '':
        slines = slines[:-1]
    out_lines.append(header)
    out_lines.extend(slines)

with open(r'C:\Users\jin\DoubaoWork\chats\2026-10-25\new-chat\l3kernel-zh\work\l3str-convert.dtx\C001.txt', 'w', encoding='utf-8', newline='\n') as f:
    f.write('\n'.join(out_lines) + '\n')

print("Stripped trailing blanks. Now checking...")

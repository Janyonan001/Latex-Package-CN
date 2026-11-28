# -*- coding: utf-8 -*-
import re

def load(path, skip_header):
    lines = open(path, encoding='utf-8').read().split('\n')
    if skip_header:
        lines = lines[1:]
    while lines and lines[-1] == '':
        lines.pop()
    return lines

orig = load(r'C:\Users\jin\DoubaoWork\chats\2026-10-25\new-chat\l3kernel-zh\work\l3box.dtx\seg4_orig.txt', True)
orig = [re.sub(r'^\s*\d+\|\s?', '', l) for l in orig]
mine = load(r'C:\Users\jin\DoubaoWork\chats\2026-10-25\new-chat\l3kernel-zh\work\l3box.dtx\C003.txt', True)

def cmd(l):
    m = re.match(r'^\s*\\([a-zA-Z@]+)', l)
    return m.group(1) if m else ('' if l.strip()=='' else 'PROSE')

i=j=0
n=len(orig); m=len(mine)
while i<n and j<m:
    co=cmd(orig[i]); cm=cmd(mine[j])
    if co==cm:
        i+=1; j+=1; continue
    # run of prose
    o_run=[]; k=i
    while k<n and cmd(orig[k])=='PROSE':
        o_run.append(orig[k]); k+=1
    m_run=[]; l=j
    while l<m and cmd(mine[l])=='PROSE':
        m_run.append(mine[l]); l+=1
    if len(o_run)!=len(m_run):
        print(f"### at orig#{i} mine#{j}: orig={len(o_run)} mine={len(m_run)}")
        for x in o_run: print("  O|", x)
        for x in m_run: print("  M|", x)
        print()
    i=k; j=l
print("END", i,j,n,m)
